-- F3: usuario de aplicación con mínimo privilegio (PostgreSQL)
CREATE ROLE appuser LOGIN PASSWORD 'Fuerte#2025';
GRANT CONNECT ON DATABASE postgres TO appuser;
GRANT USAGE ON SCHEMA public TO appuser;
GRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA public TO appuser;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO appuser;   -- necesario para los SERIAL en INSERT
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT,INSERT,UPDATE,DELETE ON TABLES TO appuser;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE ON SEQUENCES TO appuser;

-- F6: rol dedicado a copias de seguridad (solo lectura; evita ampliar los permisos de la aplicación)
CREATE ROLE backup LOGIN PASSWORD 'Backup#2025';
GRANT pg_read_all_data TO backup;
