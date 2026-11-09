-- =====================================================================
-- SIGIC-ESPOCH - BANCO HISTÓRICO DE CERTIFICADOS Y CONTROL DE ENTREGA
-- Archivo: 04_certificados.sql
-- Propósito: Almacenamiento permanente de certificados ante purgas periódicas
--            de Cisco NetAcad, control de entrega y emisión de constancias
-- =====================================================================

USE sigic_espoch;

-- 1. Tabla de Banco de Certificados Históricos y Actuales
CREATE TABLE IF NOT EXISTS certificados (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_emision VARCHAR(100) UNIQUE NOT NULL,      -- ID único de emisión / NetAcad Cert ID
    usuario_id INT NULL,                              -- Vínculo a usuario si está registrado
    prematricula_id INT NULL,                         -- Vínculo a matrícula si es del sistema actual
    estudiante_nombres VARCHAR(150) NOT NULL,
    estudiante_cedula VARCHAR(20) NOT NULL,
    estudiante_correo VARCHAR(150) NULL,
    curso_nombre VARCHAR(150) NOT NULL,
    periodo VARCHAR(50) NOT NULL,                     -- Año / ciclo (ej: 2021, 2022, 2023, 2026-I)
    horas_academicas INT NOT NULL DEFAULT 40,
    skills TEXT NULL,                                 -- Competencias desarrolladas (separadas por comas)
    fecha_emision DATE NOT NULL,
    obtuvo_certificado BOOLEAN NOT NULL DEFAULT TRUE, -- ¿Obtuvo o no el certificado?
    entregado BOOLEAN NOT NULL DEFAULT FALSE,         -- ¿Fue entregado al estudiante?
    fecha_entrega DATE NULL,
    entregado_por VARCHAR(150) NULL,                  -- Nombre del custodio/coordinador que entregó
    tipo_documento ENUM('certificado', 'insignia', 'logro') DEFAULT 'certificado',
    archivo_url VARCHAR(255) NULL,                    -- Enlace a la nube / repositorio local
    observacion VARCHAR(255) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL,
    FOREIGN KEY (prematricula_id) REFERENCES prematriculas(id) ON DELETE SET NULL,
    INDEX idx_cedula (estudiante_cedula),
    INDEX idx_curso (curso_nombre),
    INDEX idx_periodo (periodo)
);

-- 2. Inserción de Semillas Iniciales del Banco Histórico del Ingeniero
-- (Incluye los cursos del ejemplo de NetAcad y registros anteriores al 2024 purgados de NetAcad)
INSERT INTO certificados 
(codigo_emision, estudiante_nombres, estudiante_cedula, estudiante_correo, curso_nombre, periodo, horas_academicas, skills, fecha_emision, obtuvo_certificado, entregado, fecha_entrega, entregado_por, tipo_documento, observacion)
VALUES
-- Caso real del estudiante Anthony Abad (como en el ejemplo de NetAcad proporcionado)
('1942f6e2-6e7f-4eee-9ffc-86a430bae197', 'Anthony Gabriel Abad Abad', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos básicos de redes', '2026', 22, 'Protocols Standards, Application Layer Services, Network Media, Wireless Access, Network Types, IPv4 Addresses', '2026-09-07', TRUE, TRUE, '2026-09-15', 'Ing. Marco Vinicio Ramos', 'certificado', 'Certificado oficial descargado y validado de NetAcad'),

('INS-2026-ANTHONY-01', 'Anthony Gabriel Abad Abad', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos básicos de redes', '2026', 22, 'Insignia Digital Cisco Credly Verificada', '2026-09-07', TRUE, TRUE, '2026-09-15', 'Ing. Marco Vinicio Ramos', 'insignia', 'Insignia digital emitida en Credly'),

('LOG-2026-ANTHONY-02', 'Anthony Gabriel Abad Abad', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos Básicos de Protocolos y Servicios', '2026', 10, 'OSI Model, TCP/IP, DNS, DHCP, HTTP', '2026-08-20', TRUE, TRUE, '2026-08-25', 'Ing. Marco Vinicio Ramos', 'logro', 'Aprobación de módulo práctico de protocolos'),

-- Certificados de años anteriores purgados de Cisco NetAcad (2021 - 2023)
('NETACAD-2022-CCNA1-042', 'Carlos Antonio Alvaro Torres', '1709998877', 'carlos.alvaro@gmail.com', 'CCNAv7: Introducción a Redes', '2022', 70, 'Ethernet Switching, IPv4/IPv6 Addressing, Subnetting, Router Configuration', '2022-07-28', TRUE, TRUE, '2022-08-05', 'Ing. Marco Vinicio Ramos', 'certificado', 'Histórico rescatado del banco local de certificados 2022'),

('NETACAD-2023-CCNA2-108', 'Bryan Paul Caguana Lalaleo', '0602899684', 'bryan.caguana@espoch.edu.ec', 'CCNAv7: Switching, Routing & Wireless Essentials', '2023', 70, 'VLANs, Inter-VLAN Routing, STP, EtherChannel, DHCPv4, SLAAC', '2023-11-14', TRUE, FALSE, NULL, NULL, 'certificado', 'Obtuvo certificado pero está pendiente de retiro físico/digital'),

('NETACAD-2021-DEVNET-019', 'David Fernando Morales', '0603789012', 'david.morales@espoch.edu.ec', 'Cisco DevNet Associate', '2021', 60, 'Python API Automation, REST APIs, JSON/XML, Git, Webex Teams SDK', '2021-12-10', TRUE, TRUE, '2021-12-18', 'Ing. Marco Vinicio Ramos', 'certificado', 'Histórico rescatado del banco local 2021 purgado por Cisco'),

('NETACAD-2023-CYBER-055', 'Kevin Patricio Guallpa', '0604456789', 'kevin.guallpa@espoch.edu.ec', 'Cisco CyberOps Associate', '2023', 60, 'Security Monitoring, Incident Response, Cryptography, Wireshark, SIEM', '2023-08-19', TRUE, FALSE, NULL, NULL, 'certificado', 'Pendiente de entrega de constancia'),

('NETACAD-2024-CCNA3-012', 'Martín Ronquillo', '0605123456', 'martin.ronquillo@espoch.edu.ec', 'CCNAv7: Enterprise Networking, Security & Automation', '2024', 70, 'OSPFv2, Network Security, ACLs, NAT, WAN Technologies, Network Automation', '2024-03-22', TRUE, TRUE, '2024-03-30', 'Ing. Marco Vinicio Ramos', 'certificado', 'Entregado formalmente en sesión presencial');
