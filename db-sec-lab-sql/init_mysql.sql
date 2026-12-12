-- Esquema y datos de prueba de MySQL (se ejecuta solo al crear el volumen)
USE tienda;

CREATE TABLE usuarios (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    nombre     VARCHAR(50)  NOT NULL,
    email      VARCHAR(100) NOT NULL,
    contrasena VARCHAR(64)  NOT NULL,
    rol        VARCHAR(20)  NOT NULL DEFAULT 'cliente'
);

CREATE TABLE productos (
    id     INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80)   NOT NULL,
    precio DECIMAL(8,2)  NOT NULL
);

INSERT INTO usuarios (nombre, email, contrasena, rol) VALUES
 ('ana',   'ana@tienda.test',   '5f4dcc3b5aa765d61d8327deb882cf99', 'cliente'),
 ('luis',  'luis@tienda.test',  'e10adc3949ba59abbe56e057f20f883e', 'cliente'),
 ('admin', 'admin@tienda.test', '21232f297a57a5a743894a0e4a801fc3', 'admin');

INSERT INTO productos (nombre, precio) VALUES
 ('Teclado mecanico', 59.90), ('Raton inalambrico', 24.50), ('Monitor 24 pulgadas', 139.00);
