-- Esquema y datos de prueba de PostgreSQL (se ejecuta solo al crear el volumen)
CREATE TABLE usuarios (
    id         SERIAL PRIMARY KEY,
    nombre     VARCHAR(50)  NOT NULL,
    email      VARCHAR(100) NOT NULL,
    contrasena VARCHAR(64)  NOT NULL,
    rol        VARCHAR(20)  NOT NULL DEFAULT 'cliente'
);

INSERT INTO usuarios (nombre, email, contrasena, rol) VALUES
 ('ana',   'ana@tienda.test',   '5f4dcc3b5aa765d61d8327deb882cf99', 'cliente'),
 ('luis',  'luis@tienda.test',  'e10adc3949ba59abbe56e057f20f883e', 'cliente'),
 ('marta', 'marta@tienda.test', '25d55ad283aa400af464c76d713c07ad', 'cliente'),
 ('admin', 'admin@tienda.test', '21232f297a57a5a743894a0e4a801fc3', 'admin');
