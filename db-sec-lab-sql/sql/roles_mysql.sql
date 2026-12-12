-- F3: usuario de aplicación con mínimo privilegio (MySQL)
CREATE USER 'app'@'%' IDENTIFIED BY 'Fuerte#2025';
GRANT SELECT,INSERT,UPDATE,DELETE ON tienda.* TO 'app'@'%';

-- F6: usuario dedicado a copias de seguridad (solo lectura, solo desde el propio contenedor)
CREATE USER 'backup'@'localhost' IDENTIFIED BY 'Backup#2025';
GRANT SELECT, SHOW VIEW, TRIGGER ON tienda.* TO 'backup'@'localhost';
