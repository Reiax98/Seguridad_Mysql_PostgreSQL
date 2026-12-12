# db-sec-lab-sql: hardening de PostgreSQL y MySQL con Python

Laboratorio reproducible de la Actividad 2 (Seguridad en Bases de Datos). Se parte de un entorno
deliberadamente inseguro (F0), se explota (F2) y se aplican contramedidas (F3 a F6) hasta
comprobar que los ataques ya no funcionan (F7).

> Solo para laboratorio. El baseline inseguro no debe exponerse nunca fuera de tu máquina.

## Requisitos

- Docker y Docker Compose v2 (`docker compose version`)
- Opcional en el anfitrión: `psql`, `mysql`, `nmap`, `openssl` (si no los tienes, cada paso indica la alternativa con contenedor)

## Estructura

```
db-sec-lab-sql/
├─ docker-compose.yml            # F0: baseline inseguro
├─ docker-compose.seguro.yml     # F3: contraseñas, usuarios mínimos, sin puertos
├─ docker-compose.tls.yml        # F4: TLS + auditoría (se combina con el anterior)
├─ app/
│  ├─ vulnerable.py              # concatenación SQL (SQLi)
│  ├─ seguro.py                  # consultas parametrizadas + validación
│  └─ requirements.txt
├─ init_postgres.sql             # esquema y datos de PostgreSQL
├─ init_mysql.sql                # esquema y datos de MySQL
├─ sql/roles_postgres.sql        # appuser (CRUD) y backup (solo lectura)
├─ sql/roles_mysql.sql           # app (CRUD) y backup (solo lectura)
├─ tls/generar_certs.sh          # certificado autofirmado (openssl)
├─ tls/pg_hba.conf               # solo conexiones cifradas con scram-sha-256
├─ mysql/custom.cnf              # require_secure_transport, general_log, slow_query_log
├─ .env.example                  # contraseñas de administración (copiar a .env)
└─ README.md
```

## Preparación

```bash
cp .env.example .env          # contraseñas de administración (no se sube a git)
./tls/generar_certs.sh        # genera tls/server.crt y tls/server.key
```

Los scripts `init_*.sql` y `sql/roles_*.sql` solo se ejecutan cuando el volumen está vacío. Para
cambiar de fase hay que borrar los volúmenes con `docker compose ... down -v`.

Las capturas pueden hacerse en cada fase; los comandos están pensados para ejecutarse desde la
raíz del repositorio.

## F0. Baseline inseguro

```bash
docker compose up -d
docker compose ps
```

La imagen `python:3.11-slim` instala las dependencias al arrancar (tarda unos segundos).

CRUD de comprobación:

```bash
docker compose exec postgres psql -U postgres -c "SELECT id,nombre,email,rol FROM usuarios;"
docker compose exec postgres psql -U postgres -c "INSERT INTO usuarios (nombre,email,contrasena) VALUES ('pepe','pepe@tienda.test','x');"
docker compose exec postgres psql -U postgres -c "UPDATE usuarios SET email='pepe@nuevo.test' WHERE nombre='pepe';"
docker compose exec postgres psql -U postgres -c "DELETE FROM usuarios WHERE nombre='pepe';"

docker compose exec mysql mysql -uroot tienda -e "SELECT * FROM productos;"
docker compose exec mysql mysql -uroot tienda -e "INSERT INTO productos (nombre,precio) VALUES ('Alfombrilla',9.95);"
docker compose exec mysql mysql -uroot tienda -e "UPDATE productos SET precio=7.95 WHERE nombre='Alfombrilla';"
docker compose exec mysql mysql -uroot tienda -e "DELETE FROM productos WHERE nombre='Alfombrilla';"
```

## F1. Reconocimiento

```bash
nmap -p 5432,3306 localhost                       # alternativa: ss -tlnp | grep -E '5432|3306'
docker compose exec postgres sh -c "grep -v '^#' /var/lib/postgresql/data/pg_hba.conf | grep -v '^$'"
docker compose exec postgres psql -U postgres -c "SHOW log_connections;" -c "\du"
docker compose exec mysql mysql -uroot -e "SELECT user,host,plugin,authentication_string='' AS sin_password FROM mysql.user;"
docker compose exec mysql mysql -uroot -e "SHOW VARIABLES WHERE Variable_name IN ('general_log','slow_query_log','require_secure_transport');"
```

## F2. Explotación (controlada)

Acceso directo sin credenciales desde el anfitrión:

```bash
psql -h localhost -U postgres -c "SELECT id,nombre,contrasena FROM usuarios;"
mysql -h 127.0.0.1 -u root -e "SELECT id,nombre,contrasena,rol FROM tienda.usuarios;"
```

Sin clientes instalados (Linux, macOS o Windows con Docker Desktop):

```bash
docker run --rm --add-host=host.docker.internal:host-gateway postgres:15 psql -h host.docker.internal -U postgres -c "SELECT id,nombre,contrasena FROM usuarios;"
docker run --rm --add-host=host.docker.internal:host-gateway mysql:8 mysql -h host.docker.internal -u root -e "SELECT id,nombre,contrasena,rol FROM tienda.usuarios;"
```

Inyección SQL (SELECT en PostgreSQL e INSERT en MySQL):

```bash
docker compose exec app python vulnerable.py buscar ana
docker compose exec app python vulnerable.py buscar "x' OR '1'='1"
docker compose exec app python vulnerable.py buscar "x' UNION SELECT id, nombre||':'||contrasena FROM usuarios -- "
docker compose exec app python vulnerable.py registrar "eve','eve@x.com','x','admin') -- " "a@a.com"
```

## F3. Defensa mínima

```bash
docker compose down -v
docker compose -f docker-compose.seguro.yml up -d
docker compose -f docker-compose.seguro.yml ps
```

Verificación:

```bash
nmap -p 5432,3306 localhost                       # puertos cerrados
psql -h localhost -U postgres -c "select 1"       # conexión rechazada
docker compose -f docker-compose.seguro.yml exec postgres psql -h 127.0.0.1 -U postgres -w -c "select 1"   # exige contraseña
docker compose -f docker-compose.seguro.yml exec mysql mysql -uroot -e "select 1"                          # acceso denegado

docker compose -f docker-compose.seguro.yml exec app python seguro.py buscar ana
docker compose -f docker-compose.seguro.yml exec app python seguro.py buscar "x' OR '1'='1"
docker compose -f docker-compose.seguro.yml exec -e VALIDAR=0 app python seguro.py buscar "x' OR '1'='1"
docker compose -f docker-compose.seguro.yml exec app python seguro.py registrar "eve','eve@x.com','x','admin') -- " "a@a.com"
```

Mínimo privilegio (la contraseña se pasa por variable de entorno para no escribirla en el comando):

```bash
S="docker compose -f docker-compose.seguro.yml"
$S exec -e PGPASSWORD='Fuerte#2025' postgres psql -U appuser -d postgres -c "DROP TABLE usuarios;"
$S exec -e PGPASSWORD='Fuerte#2025' postgres psql -U appuser -d postgres -c "CREATE ROLE evil SUPERUSER;"
$S exec -e PGPASSWORD='Fuerte#2025' postgres psql -U appuser -d postgres -c "SELECT rolname FROM pg_authid;"
$S exec -e MYSQL_PWD='Fuerte#2025' mysql mysql -uapp -e "SHOW GRANTS;"
$S exec -e MYSQL_PWD='Fuerte#2025' mysql mysql -uapp -e "DROP TABLE tienda.usuarios;"
$S exec -e MYSQL_PWD='Fuerte#2025' mysql mysql -uapp -e "SELECT user FROM mysql.user;"
```

## F4. Auditoría y TLS

```bash
F="-f docker-compose.seguro.yml -f docker-compose.tls.yml"
docker compose $F up -d
```

TLS (PostgreSQL con el certificado de openssl y MySQL con TLS obligatorio):

```bash
docker compose $F exec app python seguro.py tls
docker compose $F exec -e PGPASSWORD='Fuerte#2025' postgres psql "host=127.0.0.1 user=appuser dbname=postgres sslmode=disable" -c "select 1"      # rechazada: sin cifrado
docker compose $F exec -e PGPASSWORD='Fuerte#2025' postgres psql "host=127.0.0.1 user=appuser dbname=postgres sslmode=require" -c "SELECT ssl, version, cipher, bits FROM pg_stat_ssl WHERE pid = pg_backend_pid();"
docker compose $F exec -e MYSQL_PWD='Fuerte#2025' mysql mysql -h 127.0.0.1 -uapp --ssl-mode=DISABLED -e "select 1"
docker compose $F exec -e MYSQL_PWD='Fuerte#2025' mysql mysql -h 127.0.0.1 -uapp --ssl-mode=REQUIRED -e "SHOW SESSION STATUS LIKE 'Ssl_version';"
```

Generar eventos y consultar los registros:

```bash
docker compose $F exec -e PGPASSWORD=mala postgres psql "host=127.0.0.1 user=postgres dbname=postgres sslmode=require" -c "select 1"   # fallo de autenticación
docker compose $F exec -e PGPASSWORD='Admin#Pg2025' postgres psql "host=127.0.0.1 user=postgres dbname=postgres sslmode=require" -c "select pg_sleep(1.5)"
docker compose $F logs postgres | grep -E "connection|authentication|statement|duration|FATAL"

docker compose $F exec -e MYSQL_PWD='Admin#My2025' mysql mysql -uroot -e "SELECT nombre FROM tienda.usuarios WHERE id=1; SELECT SLEEP(2);"
docker compose $F exec mysql tail -n 5 /var/lib/mysql/general.log
docker compose $F exec mysql tail -n 6 /var/lib/mysql/slow.log
```

## F5. Cifrado en reposo (pgcrypto)

```bash
P="docker compose -f docker-compose.seguro.yml -f docker-compose.tls.yml exec -T -e PGPASSWORD=Admin#Pg2025 postgres psql -U postgres -d postgres"
$P -c "CREATE EXTENSION IF NOT EXISTS pgcrypto;"
$P -c "ALTER TABLE usuarios ADD COLUMN email_enc BYTEA;"
$P -c "UPDATE usuarios SET email_enc = pgp_sym_encrypt(email, 'Pass#Demo2025');"
$P -c "SELECT id, nombre, encode(email_enc,'hex') AS email_cifrado FROM usuarios;"
$P -c "SELECT id, nombre, pgp_sym_decrypt(email_enc, 'Pass#Demo2025') AS email FROM usuarios;"
$P -c "ALTER TABLE usuarios DROP COLUMN email;"       # se elimina el dato en claro
$P -c "VACUUM FULL usuarios;"                         # reescribe la tabla sin versiones antiguas
```

Lo que ve la aplicación sin la clave:

```bash
docker compose -f docker-compose.seguro.yml -f docker-compose.tls.yml exec -e PGPASSWORD='Fuerte#2025' postgres psql -U appuser -d postgres -c "SELECT id,nombre,left(encode(email_enc,'hex'),24) FROM usuarios;" -c "SELECT pgp_sym_decrypt(email_enc,'clave-incorrecta') FROM usuarios LIMIT 1;"
```

## F6. Copias de seguridad y restauración

```bash
F="-f docker-compose.seguro.yml -f docker-compose.tls.yml"

# PostgreSQL: volcado con el rol de solo lectura "backup" y restauración en otra base
docker compose $F exec -T -e PGPASSWORD='Backup#2025' postgres pg_dump -h 127.0.0.1 -U backup -F c postgres > backup_pg.dump
docker compose $F exec -T -e PGPASSWORD=Admin#Pg2025 postgres createdb -U postgres restore_test
docker compose $F exec -T -e PGPASSWORD=Admin#Pg2025 postgres pg_restore -U postgres -d restore_test < backup_pg.dump
for db in postgres restore_test; do
  docker compose $F exec -T -e PGPASSWORD=Admin#Pg2025 postgres psql -U postgres -d $db -Atc \
  "SELECT '$db', count(*), md5(string_agg(id||nombre||contrasena||rol||encode(email_enc,'hex'), ',' ORDER BY id)) FROM usuarios"
done
grep -c "tienda.test" backup_pg.dump        # 0: no hay correos en claro en la copia

# MySQL
docker compose $F exec -T -e MYSQL_PWD='Backup#2025' mysql mysqldump -u backup --single-transaction --no-tablespaces tienda > backup_mysql.sql
docker compose $F exec -T -e MYSQL_PWD='Admin#My2025' mysql mysql -uroot -e "CREATE DATABASE tienda_restore;"
docker compose $F exec -T -e MYSQL_PWD='Admin#My2025' mysql mysql -uroot tienda_restore < backup_mysql.sql
docker compose $F exec -T -e MYSQL_PWD='Admin#My2025' mysql mysql -uroot -e "CHECKSUM TABLE tienda.usuarios, tienda_restore.usuarios, tienda.productos, tienda_restore.productos;"

# Cifrado de la copia con openssl (opcional)
openssl enc -aes-256-cbc -pbkdf2 -salt -in backup_pg.dump -out backup_pg.dump.enc
```

## F7. Verificación final

Se repiten los ataques de F2 contra el entorno final (F3 + F4): deben fallar.

```bash
F="-f docker-compose.seguro.yml -f docker-compose.tls.yml"
nmap -p 5432,3306 localhost
psql -h localhost -U postgres -c "select 1"
docker compose $F exec -e VALIDAR=0 app python seguro.py buscar "x' OR '1'='1"
docker compose $F exec app python seguro.py registrar "eve','eve@x.com','x','admin') -- " "a@a.com"
docker compose $F exec mysql mysql -uroot -e "select 1"
docker compose $F exec app python seguro.py tls
docker compose $F logs postgres | tail -n 15
```

## Limpieza

```bash
docker compose -f docker-compose.seguro.yml -f docker-compose.tls.yml down -v
```

## Notas

- Las contraseñas del documento (`Fuerte#2025`, `Admin#...`, `Backup#2025`) son de laboratorio. En un
  entorno real se gestionarían con un gestor de secretos.
- La imagen oficial de PostgreSQL no incluye `pgaudit`; se usa `log_connections`,
  `log_disconnections`, `log_statement = ddl` y `log_min_duration_statement` (ver informe).
- La imagen oficial deja `trust` en las conexiones de loopback aunque se defina contraseña; en
  `docker-compose.seguro.yml` se corrige con `POSTGRES_INITDB_ARGS`.
# Seguridad_Mysql_PostgreSQL
