const express = require('express');
const router = express.Router();
const adminController = require('../controllers/adminController');
const { verificarToken, esAdmin } = require('../middleware/auth');

// Todas las rutas en /api/admin requieren autenticación y rol de administrador
router.use(verificarToken, esAdmin);

// Métricas y catálogo
router.get('/metricas', adminController.getMetricas);
router.get('/cursos-catalogo', adminController.getCursosCatalogo);

// CRUD de Paralelos / Ofertas (Fase 2)
router.get('/ofertas', adminController.getOfertas);
router.get('/ofertas/:id', adminController.getOfertaById);
router.post('/ofertas', adminController.createOferta);
router.put('/ofertas/:id', adminController.updateOferta);
router.delete('/ofertas/:id', adminController.deleteOferta);

// FASE 4: Auditoría de Pagos, Comprobantes y Confirmación de Paralelos (Umbral 15 Alumnos)
router.get('/prematriculas', adminController.getPrematriculas);
router.get('/pagos/pendientes', adminController.getPagosPendientes);
router.put('/pagos/:id/verificar', adminController.verificarPago);
router.post('/ofertas/:id/confirmar', adminController.confirmarParalelo);
router.post('/ofertas/:id/prorrogar', adminController.prorrogarOferta);

// FASE 5: Módulo de Reportes Institucionales, Nóminas y Actas Oficiales
router.get('/ofertas/:id/reporte-csv', adminController.exportarNominaCsv);
router.get('/ofertas/:id/acta-apertura', adminController.getActaApertura);

module.exports = router;
