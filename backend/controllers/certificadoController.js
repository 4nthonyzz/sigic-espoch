const Certificado = require('../models/Certificado');

const certificadoController = {
    // Listar certificados en el banco con filtros dinámicos
    getCertificados: async (req, res) => {
        try {
            const certificados = await Certificado.findAll(req.query);
            res.json({
                success: true,
                total: certificados.length,
                data: certificados
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Obtener un certificado por ID
    getCertificadoById: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const certificado = await Certificado.findById(id);

            if (!certificado) {
                return res.status(404).json({ success: false, error: 'Certificado no encontrado en el banco.' });
            }

            res.json({ success: true, data: certificado });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Buscar certificados de un estudiante para la vista de perfil (Insignias y Certificados)
    getCertificadosEstudiante: async (req, res) => {
        try {
            const criterio = req.params.criterio; // Cédula, correo o ID de usuario
            const certificados = await Certificado.findByEstudiante(criterio);

            const totalInsignias = certificados.filter(c => c.tipo_documento === 'insignia').length;
            const cursosAprobados = new Set(certificados.filter(c => c.obtuvo_certificado).map(c => c.curso_nombre)).size;

            res.json({
                success: true,
                estudiante: criterio,
                metricas: {
                    insignias_obtenidas: totalInsignias,
                    cursos_completados: cursosAprobados,
                    total_documentos: certificados.length
                },
                data: certificados
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Registrar nuevo certificado en el banco histórico
    crearCertificado: async (req, res) => {
        try {
            const nuevoCertificado = await Certificado.create(req.body);
            res.status(201).json({
                success: true,
                message: 'Certificado registrado exitosamente en el Banco Histórico.',
                data: nuevoCertificado
            });
        } catch (error) {
            const status = error.message.includes('ya se encuentra') ? 409 : 400;
            res.status(status).json({ success: false, error: error.message });
        }
    },

    // Actualizar datos de un certificado
    actualizarCertificado: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const certificadoActualizado = await Certificado.update(id, req.body);
            res.json({
                success: true,
                message: 'Certificado actualizado exitosamente.',
                data: certificadoActualizado
            });
        } catch (error) {
            res.status(400).json({ success: false, error: error.message });
        }
    },

    // Control de entrega: Marcar si fue entregado o no al estudiante
    marcarEntrega: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const { entregado, fecha_entrega, entregado_por } = req.body;

            const certificadoActualizado = await Certificado.marcarEntrega(id, {
                entregado,
                fecha_entrega,
                entregado_por
            });

            res.json({
                success: true,
                message: certificadoActualizado.entregado
                    ? '✅ Certificado marcado formalmente como ENTREGADO.'
                    : 'ℹ️ Certificado registrado como PENDIENTE de entrega.',
                data: certificadoActualizado
            });
        } catch (error) {
            res.status(400).json({ success: false, error: error.message });
        }
    },

    // Métricas del banco histórico
    getMetricasBanco: async (req, res) => {
        try {
            const stats = await Certificado.getEstadisticas();
            res.json({ success: true, data: stats });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Emitir Constancia / Reporte Oficial de Aprobación Institucional
    generarConstanciaReporte: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const constancia = await Certificado.generarConstancia(id);
            res.json({ success: true, data: constancia });
        } catch (error) {
            res.status(404).json({ success: false, error: error.message });
        }
    },

    // Exportar todo el banco de certificados a CSV con UTF-8 BOM para Excel
    exportarBancoCsv: async (req, res) => {
        try {
            const certificados = await Certificado.findAll(req.query);

            const BOM = '\uFEFF';
            let csv = BOM;
            csv += 'ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO\r\n';
            csv += 'FACULTAD DE INFORMÁTICA Y ELECTRÓNICA - ACADEMIA CISCO\r\n';
            csv += 'BANCO HISTÓRICO DE CERTIFICADOS Y AUDITORÍA DE ENTREGAS\r\n';
            csv += `FECHA DE GENERACIÓN: ${new Date().toLocaleDateString('es-EC')} | TOTAL REGISTROS: ${certificados.length}\r\n\r\n`;

            csv += 'No,Código Emisión,Cédula,Estudiante,Curso,Periodo,Horas,Obtuvo Certificado,Entregado,Fecha Entrega,Entregado Por,Tipo Documento,Observaciones\r\n';

            certificados.forEach((c, index) => {
                const fila = [
                    index + 1,
                    `"${c.codigo_emision}"`,
                    `"${c.estudiante_cedula}"`,
                    `"${c.estudiante_nombres.replace(/"/g, '""')}"`,
                    `"${c.curso_nombre.replace(/"/g, '""')}"`,
                    `"${c.periodo}"`,
                    c.horas_academicas,
                    c.obtuvo_certificado ? 'SÍ' : 'NO',
                    c.entregado ? 'SÍ' : 'NO',
                    c.fecha_entrega ? c.fecha_entrega.split('T')[0] : 'N/A',
                    `"${(c.entregado_por || 'N/A').replace(/"/g, '""')}"`,
                    c.tipo_documento.toUpperCase(),
                    `"${(c.observacion || '').replace(/"/g, '""')}"`
                ].join(',');
                csv += fila + '\r\n';
            });

            res.setHeader('Content-Type', 'text/csv; charset=utf-8');
            res.setHeader('Content-Disposition', `attachment; filename=BANCO_CERTIFICADOS_CISCO_ESPOCH_${Date.now()}.csv`);
            res.status(200).send(csv);
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    }
};

module.exports = certificadoController;
