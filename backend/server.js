const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Importar rutas
const bienesRoutes = require('./routes/bienes');
const cursosRoutes = require('./routes/cursos');
const authRoutes = require('./routes/auth');
const adminRoutes = require('./routes/admin');
const ofertasRoutes = require('./routes/ofertas');
const prematriculaRoutes = require('./routes/prematricula');
const certificadosRoutes = require('./routes/certificados');

// Rutas de la API (según SRS Sección 2.1)
app.use('/api/bienes', bienesRoutes);
app.use('/api/cursos', cursosRoutes);
app.use('/api/auth', authRoutes);
app.use('/api/admin', adminRoutes);
app.use('/api/ofertas', ofertasRoutes);
app.use('/api/prematricula', prematriculaRoutes);
app.use('/api/certificados', certificadosRoutes);

// Ruta de health check
app.get('/api/health', (req, res) => {
    res.json({ status: 'OK', system: 'SIGIC-ESPOCH', version: '1.0' });
});

// Manejo de errores global
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({ 
        error: 'Error interno del servidor',
        message: process.env.NODE_ENV === 'development' ? err.message : undefined
    });
});

// Inicializador de base de datos para Banco de Certificados (respaldo ante purgas de NetAcad)
const initBancoCertificados = async () => {
    try {
        const db = require('./config/database');
        await db.query(`
            CREATE TABLE IF NOT EXISTS certificados (
                id INT AUTO_INCREMENT PRIMARY KEY,
                codigo_emision VARCHAR(100) UNIQUE NOT NULL,
                usuario_id INT NULL,
                prematricula_id INT NULL,
                estudiante_nombres VARCHAR(150) NOT NULL,
                estudiante_cedula VARCHAR(20) NOT NULL,
                estudiante_correo VARCHAR(150) NULL,
                curso_nombre VARCHAR(150) NOT NULL,
                periodo VARCHAR(50) NOT NULL,
                horas_academicas INT NOT NULL DEFAULT 40,
                skills TEXT NULL,
                fecha_emision DATE NOT NULL,
                obtuvo_certificado BOOLEAN NOT NULL DEFAULT TRUE,
                entregado BOOLEAN NOT NULL DEFAULT FALSE,
                fecha_entrega DATE NULL,
                entregado_por VARCHAR(150) NULL,
                tipo_documento ENUM('certificado', 'insignia', 'logro') DEFAULT 'certificado',
                archivo_url VARCHAR(255) NULL,
                observacion VARCHAR(255) NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_cedula (estudiante_cedula),
                INDEX idx_curso (curso_nombre)
            )
        `);

        const [rows] = await db.query('SELECT COUNT(*) AS total FROM certificados');
        if (rows[0].total === 0) {
            await db.query(`
                INSERT INTO certificados 
                (codigo_emision, estudiante_nombres, estudiante_cedula, estudiante_correo, curso_nombre, periodo, horas_academicas, skills, fecha_emision, obtuvo_certificado, entregado, fecha_entrega, entregado_por, tipo_documento, observacion)
                VALUES
                ('1942f6e2-6e7f-4eee-9ffc-86a430bae197', 'Anthony Paul Abad Romero', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos básicos de redes', '2026', 22, 'Protocols Standards, Application Layer Services, Network Media, Wireless Access, Network Types, IPv4 Addresses', '2026-09-07', 1, 1, '2026-09-15', 'Ing. Marco Vinicio Ramos', 'certificado', 'Certificado oficial descargado y validado de NetAcad'),
                ('INS-2026-ANTHONY-01', 'Anthony Paul Abad Romero', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos básicos de redes', '2026', 22, 'Insignia Digital Cisco Credly Verificada', '2026-09-07', 1, 1, '2026-09-15', 'Ing. Marco Vinicio Ramos', 'insignia', 'Insignia digital emitida en Credly'),
                ('LOG-2026-ANTHONY-02', 'Anthony Paul Abad Romero', '0604889240', 'anthony.abad@espoch.edu.ec', 'Conceptos Básicos de Protocolos y Servicios', '2026', 10, 'OSI Model, TCP/IP, DNS, DHCP, HTTP', '2026-08-20', 1, 1, '2026-08-25', 'Ing. Marco Vinicio Ramos', 'logro', 'Aprobación de módulo práctico de protocolos'),
                ('NETACAD-2022-CCNA1-042', 'Carlos Antonio Alvaro Torres', '1709998877', 'carlos.alvaro@gmail.com', 'CCNAv7: Introducción a Redes', '2022', 70, 'Ethernet Switching, IPv4/IPv6 Addressing, Subnetting, Router Configuration', '2022-07-28', 1, 1, '2022-08-05', 'Ing. Marco Vinicio Ramos', 'certificado', 'Histórico rescatado del banco local de certificados 2022'),
                ('NETACAD-2023-CCNA2-108', 'Bryan Paul Caguana Lalaleo', '0602899684', 'bryan.caguana@espoch.edu.ec', 'CCNAv7: Switching, Routing & Wireless Essentials', '2023', 70, 'VLANs, Inter-VLAN Routing, STP, EtherChannel, DHCPv4, SLAAC', '2023-11-14', 1, 0, NULL, NULL, 'certificado', 'Obtuvo certificado pero está pendiente de retiro físico/digital'),
                ('NETACAD-2021-DEVNET-019', 'David Fernando Morales', '0603789012', 'david.morales@espoch.edu.ec', 'Cisco DevNet Associate', '2021', 60, 'Python API Automation, REST APIs, JSON/XML, Git, Webex Teams SDK', '2021-12-10', 1, 1, '2021-12-18', 'Ing. Marco Vinicio Ramos', 'certificado', 'Histórico rescatado del banco local 2021 purgado por Cisco'),
                ('NETACAD-2023-CYBER-055', 'Kevin Patricio Guallpa', '0604456789', 'kevin.guallpa@espoch.edu.ec', 'Cisco CyberOps Associate', '2023', 60, 'Security Monitoring, Incident Response, Cryptography, Wireshark, SIEM', '2023-08-19', 1, 0, NULL, NULL, 'certificado', 'Pendiente de entrega de constancia'),
                ('NETACAD-2024-CCNA3-012', 'Martín Ronquillo', '0605123456', 'martin.ronquillo@espoch.edu.ec', 'CCNAv7: Enterprise Networking, Security & Automation', '2024', 70, 'OSPFv2, Network Security, ACLs, NAT, WAN Technologies, Network Automation', '2024-03-22', 1, 1, '2024-03-30', 'Ing. Marco Vinicio Ramos', 'certificado', 'Entregado formalmente en sesión presencial')
            `);
            console.log('✅ Banco histórico de certificados inicializado con semillas.');
        }
    } catch(err) {
        console.log('ℹ️ Nota de inicialización:', err.message);
    }
};

app.listen(PORT, async () => {
    console.log(`✅ SIGIC-ESPOCH Backend corriendo en http://localhost:${PORT}`);
    console.log(`📋 API endpoints: /api/bienes, /api/cursos, /api/certificados`);
    await initBancoCertificados();
});