const Oferta = require('../models/Oferta');
const Pago = require('../models/Pago');
const Prematricula = require('../models/Prematricula');
const db = require('../config/database');

const adminController = {
    // Listar todas las ofertas / paralelos
    getOfertas: async (req, res) => {
        try {
            const ofertas = await Oferta.findAll(req.query);
            res.json({
                success: true,
                total: ofertas.length,
                data: ofertas
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Obtener una oferta por ID
    getOfertaById: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const oferta = await Oferta.findById(id);

            if (!oferta) {
                return res.status(404).json({ success: false, error: 'Oferta de curso no encontrada' });
            }

            res.json({ success: true, data: oferta });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Crear nueva oferta / paralelo
    createOferta: async (req, res) => {
        try {
            const nuevaOferta = await Oferta.create(req.body);
            res.status(201).json({
                success: true,
                message: 'Paralelo creado exitosamente',
                data: nuevaOferta
            });
        } catch (error) {
            const status = error.message.includes('RN-08') || error.message.includes('obligatorios') ? 400 : 409;
            res.status(status).json({ success: false, error: error.message });
        }
    },

    // Actualizar oferta / paralelo existente
    updateOferta: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const ofertaActualizada = await Oferta.update(id, req.body);
            res.json({
                success: true,
                message: 'Paralelo actualizado exitosamente',
                data: ofertaActualizada
            });
        } catch (error) {
            const status = error.message.includes('RN-08') ? 400 : 409;
            res.status(status).json({ success: false, error: error.message });
        }
    },

    // Eliminar o cancelar oferta
    deleteOferta: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const resultado = await Oferta.delete(id);
            res.json({
                success: true,
                message: resultado.cancelada ? resultado.message : 'Paralelo eliminado exitosamente'
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Obtener catálogo base de cursos Cisco para el selector
    getCursosCatalogo: async (req, res) => {
        try {
            const [cursos] = await db.query(
                "SELECT id, nombre, instructor, periodo, estado FROM cursos WHERE estado != 'cancelado' ORDER BY nombre ASC"
            );
            res.json({ success: true, data: cursos });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // Métricas del módulo para el dashboard administrativo
    getMetricas: async (req, res) => {
        try {
            const [totalOfertas] = await db.query("SELECT COUNT(*) AS total FROM ofertas_curso WHERE estado = 'abierta'");
            const [totalPrematriculas] = await db.query("SELECT COUNT(*) AS total FROM prematriculas");
            const [totalConfirmadas] = await db.query("SELECT COUNT(*) AS total FROM prematriculas WHERE estado = 'matriculada'");
            const [recaudado] = await db.query("SELECT COALESCE(SUM(monto), 0) AS total FROM pagos WHERE estado = 'verificado'");

            res.json({
                success: true,
                data: {
                    paralelos_abiertos: totalOfertas[0].total,
                    total_reservas: totalPrematriculas[0].total,
                    matriculados_confirmados: totalConfirmadas[0].total,
                    total_recaudado: parseFloat(recaudado[0].total)
                }
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // FASE 4: Listar todas las pre-matrículas con sus pagos para revisión del Administrador
    getPrematriculas: async (req, res) => {
        try {
            const prematriculas = await Prematricula.findAllForAdmin(req.query);
            res.json({
                success: true,
                total: prematriculas.length,
                data: prematriculas
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // FASE 4: Listar pagos pendientes de verificación
    getPagosPendientes: async (req, res) => {
        try {
            const pagos = await Pago.findPendientes();
            res.json({
                success: true,
                total: pagos.length,
                data: pagos
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // FASE 4: Verificar o rechazar un pago y formalizar matrícula si cubre costo total
    verificarPago: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const { estado, observacion } = req.body;

            if (!['verificado', 'rechazado'].includes(estado)) {
                return res.status(400).json({
                    success: false,
                    error: "El estado debe ser 'verificado' o 'rechazado'."
                });
            }

            const pagoExistente = await Pago.findById(id);
            if (!pagoExistente) {
                return res.status(404).json({ success: false, error: 'Comprobante de pago no encontrado.' });
            }

            const pagoActualizado = await Pago.updateEstado(id, estado, observacion);

            let prematriculaActualizada = null;
            let formalizada = false;

            if (estado === 'verificado') {
                const detallePrematricula = await Prematricula.findById(pagoExistente.prematricula_id);
                // Si el saldo pendiente es 0 o menor, se formaliza la matrícula definitiva
                if (detallePrematricula.saldo_pendiente <= 0.01 && detallePrematricula.estado !== 'matriculada') {
                    prematriculaActualizada = await Prematricula.actualizarEstado(pagoExistente.prematricula_id, 'matriculada');
                    formalizada = true;
                } else {
                    prematriculaActualizada = detallePrematricula;
                }
            }

            res.json({
                success: true,
                message: estado === 'verificado'
                    ? (formalizada
                        ? '✅ Pago verificado exitosamente. Matrícula formalizada en su totalidad.'
                        : '✅ Pago verificado exitosamente. Saldo pendiente registrado.')
                    : '⚠️ Pago marcado como rechazado.',
                data: {
                    pago: pagoActualizado,
                    formalizada,
                    prematricula: prematriculaActualizada
                }
            });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // FASE 4: Confirmar paralelo evaluando umbral de 15 alumnos
    confirmarParalelo: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const { forzar, justificacion } = req.body || {};

            const resultado = await Oferta.confirmarParalelo(id, { forzar, justificacion });
            res.json({
                success: true,
                message: resultado.mensaje,
                data: resultado
            });
        } catch (error) {
            const status = error.message.includes('Umbral no alcanzado') ? 409 : 400;
            res.status(status).json({ success: false, error: error.message });
        }
    },

    // FASE 4: Prorrogar fecha límite
    prorrogarOferta: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const { fecha_limite } = req.body;
            const ofertaActualizada = await Oferta.prorrogar(id, fecha_limite);
            res.json({
                success: true,
                message: 'Fecha límite de inscripción prorrogada exitosamente.',
                data: ofertaActualizada
            });
        } catch (error) {
            res.status(400).json({ success: false, error: error.message });
        }
    },

    // FASE 5: Exportar nómina oficial en CSV estructurado con UTF-8 BOM para Microsoft Excel
    exportarNominaCsv: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const oferta = await Oferta.findById(id);
            if (!oferta) {
                return res.status(404).json({ success: false, error: 'Oferta no encontrada' });
            }

            const inscritos = await Prematricula.findAllForAdmin({ oferta_id: id });

            const BOM = '\uFEFF';
            let csv = BOM;
            csv += 'ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO\r\n';
            csv += 'FACULTAD DE INFORMÁTICA Y ELECTRÓNICA - ACADEMIA CISCO\r\n';
            csv += `NÓMINA OFICIAL DE ESTUDIANTES - CURSO: ${oferta.curso_nombre.replace(/,/g, '')} - PARALELO: ${oferta.paralelo}\r\n`;
            csv += `INSTRUCTOR: ${oferta.curso_instructor || 'Ing. Marco Vinicio Ramos'} | PERIODO: ${oferta.curso_periodo} | ESTADO: ${oferta.estado.toUpperCase()}\r\n`;
            csv += `FECHA DE EMISIÓN: ${new Date().toLocaleDateString('es-EC')}\r\n\r\n`;

            csv += 'No,Cédula,Nombres y Apellidos,Correo Electrónico,Tarifa,Costo Total ($),Total Pagado ($),Saldo Pendiente ($),Estado Matrícula,Fecha Registro\r\n';

            inscritos.forEach((ins, idx) => {
                const nombreSeguro = `"${(ins.estudiante_nombre || '').replace(/"/g, '""')}"`;
                csv += `${idx + 1},${ins.estudiante_cedula || 'N/A'},${nombreSeguro},${ins.estudiante_correo},${ins.tarifa_aplicada},${ins.costo_total.toFixed(2)},${ins.total_pagado_verificado.toFixed(2)},${ins.saldo_pendiente.toFixed(2)},${ins.estado.toUpperCase()},${new Date(ins.created_at).toLocaleDateString('es-EC')}\r\n`;
            });

            const fileName = `Nomina_${oferta.curso_nombre.replace(/\s+/g, '_')}_Paralelo_${oferta.paralelo}.csv`;
            res.setHeader('Content-Type', 'text/csv; charset=utf-8');
            res.setHeader('Content-Disposition', `attachment; filename="${fileName}"`);
            res.send(csv);
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    },

    // FASE 5: Acta Oficial de Apertura y Nómina de Curso
    getActaApertura: async (req, res) => {
        try {
            const id = parseInt(req.params.id, 10);
            const oferta = await Oferta.findById(id);
            if (!oferta) {
                return res.status(404).json({ success: false, error: 'Oferta no encontrada' });
            }

            const inscritos = await Prematricula.findAllForAdmin({ oferta_id: id });

            const totalRecaudado = inscritos.reduce((sum, item) => sum + item.total_pagado_verificado, 0);
            const institucionalCount = inscritos.filter(item => item.tarifa_aplicada === 'institucional').length;
            const generalCount = inscritos.filter(item => item.tarifa_aplicada === 'general').length;

            const actaData = {
                institucion: 'ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO',
                facultad: 'FACULTAD DE INFORMÁTICA Y ELECTRÓNICA',
                unidad: 'ACADEMIA CISCO - FIE',
                titulo: 'ACTA OFICIAL DE APERTURA Y NÓMINA DE CURSO',
                periodo_academico: oferta.curso_periodo,
                curso: {
                    id: oferta.id,
                    nombre: oferta.curso_nombre,
                    paralelo: oferta.paralelo,
                    instructor: oferta.curso_instructor || 'Ing. Marco Vinicio Ramos Valencia',
                    estado: oferta.estado,
                    cupo_minimo: oferta.cupo_minimo,
                    cupo_maximo: oferta.cupo_maximo,
                    total_inscritos: inscritos.length,
                    umbral_superado: inscritos.length >= oferta.cupo_minimo
                },
                estadisticas: {
                    alumnos_institucionales: institucionalCount,
                    alumnos_generales: generalCount,
                    total_matriculados: inscritos.filter(i => i.estado === 'matriculada').length,
                    total_reservados: inscritos.filter(i => i.estado === 'reservada').length,
                    total_recaudado: totalRecaudado
                },
                estudiantes: inscritos.map((ins, index) => ({
                    numero: index + 1,
                    cedula: ins.estudiante_cedula,
                    nombres: ins.estudiante_nombre,
                    correo: ins.estudiante_correo,
                    tarifa: ins.tarifa_aplicada,
                    costo_total: ins.costo_total,
                    pagado: ins.total_pagado_verificado,
                    saldo: ins.saldo_pendiente,
                    estado: ins.estado
                })),
                firmas: [
                    { cargo: 'Coordinador Academia CISCO', nombre: 'Ing. Marco Vinicio Ramos Valencia', identificador: '0602899684' },
                    { cargo: 'Instructor / Docente Asignado', nombre: oferta.curso_instructor || 'Docente Responsable FIE' },
                    { cargo: 'Decano / Subdecano FIE', nombre: 'Autoridad Institucional FIE' }
                ],
                fecha_emision: new Date().toLocaleDateString('es-EC')
            };

            res.json({ success: true, data: actaData });
        } catch (error) {
            res.status(500).json({ success: false, error: error.message });
        }
    }
};

module.exports = adminController;
