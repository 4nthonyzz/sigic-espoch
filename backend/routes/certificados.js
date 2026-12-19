const express = require('express');
const router = express.Router();
const certificadoController = require('../controllers/certificadoController');

// Rutas públicas y de consulta
router.get('/', certificadoController.getCertificados);
router.get('/metricas', certificadoController.getMetricasBanco);
router.get('/exportar-csv', certificadoController.exportarBancoCsv);
router.get('/estudiante/:criterio', certificadoController.getCertificadosEstudiante);
router.get('/:id', certificadoController.getCertificadoById);
router.get('/:id/constancia', certificadoController.generarConstanciaReporte);

// Rutas de administración y control de entrega
router.post('/', certificadoController.crearCertificado);
router.put('/:id', certificadoController.actualizarCertificado);
router.put('/:id/entrega', certificadoController.marcarEntrega);

module.exports = router;
