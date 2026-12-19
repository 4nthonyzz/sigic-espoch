const db = require('../config/database');

const Certificado = {
    // Listar todos los certificados del banco con filtros dinámicos
    findAll: async (filtros = {}) => {
        let sql = `
            SELECT 
                c.id,
                c.codigo_emision,
                c.usuario_id,
                c.prematricula_id,
                c.estudiante_nombres,
                c.estudiante_cedula,
                c.estudiante_correo,
                c.curso_nombre,
                c.periodo,
                c.horas_academicas,
                c.skills,
                c.fecha_emision,
                c.obtuvo_certificado,
                c.entregado,
                c.fecha_entrega,
                c.entregado_por,
                c.tipo_documento,
                c.archivo_url,
                c.observacion,
                c.created_at,
                c.updated_at
            FROM certificados c
        `;

        const conditions = [];
        const params = [];

        if (filtros.search) {
            conditions.push('(c.estudiante_nombres LIKE ? OR c.estudiante_cedula LIKE ? OR c.codigo_emision LIKE ? OR c.curso_nombre LIKE ?)');
            const s = `%${filtros.search}%`;
            params.push(s, s, s, s);
        }

        if (filtros.curso) {
            conditions.push('c.curso_nombre = ?');
            params.push(filtros.curso);
        }

        if (filtros.periodo) {
            conditions.push('c.periodo = ?');
            params.push(filtros.periodo);
        }

        if (filtros.entregado !== undefined && filtros.entregado !== '') {
            conditions.push('c.entregado = ?');
            params.push(filtros.entregado === 'true' || filtros.entregado === true || filtros.entregado === 1 || filtros.entregado === '1');
        }

        if (filtros.obtuvo_certificado !== undefined && filtros.obtuvo_certificado !== '') {
            conditions.push('c.obtuvo_certificado = ?');
            params.push(filtros.obtuvo_certificado === 'true' || filtros.obtuvo_certificado === true || filtros.obtuvo_certificado === 1 || filtros.obtuvo_certificado === '1');
        }

        if (filtros.tipo_documento) {
            conditions.push('c.tipo_documento = ?');
            params.push(filtros.tipo_documento);
        }

        if (conditions.length > 0) {
            sql += ' WHERE ' + conditions.join(' AND ');
        }

        sql += ' ORDER BY c.periodo DESC, c.estudiante_nombres ASC';

        const [rows] = await db.query(sql, params);
        return rows.map(r => ({
            ...r,
            obtuvo_certificado: Boolean(r.obtuvo_certificado),
            entregado: Boolean(r.entregado)
        }));
    },

    // Buscar certificado por ID
    findById: async (id) => {
        const [rows] = await db.query('SELECT * FROM certificados WHERE id = ?', [id]);
        if (rows.length === 0) return null;
        return {
            ...rows[0],
            obtuvo_certificado: Boolean(rows[0].obtuvo_certificado),
            entregado: Boolean(rows[0].entregado)
        };
    },

    // Buscar por código de emisión (NetAcad Cert ID)
    findByCodigo: async (codigo) => {
        const [rows] = await db.query('SELECT * FROM certificados WHERE codigo_emision = ?', [codigo]);
        if (rows.length === 0) return null;
        return {
            ...rows[0],
            obtuvo_certificado: Boolean(rows[0].obtuvo_certificado),
            entregado: Boolean(rows[0].entregado)
        };
    },

    // Buscar todos los certificados e insignias de un estudiante por cédula o correo
    findByEstudiante: async (criterio) => {
        const [rows] = await db.query(
            `SELECT * FROM certificados 
             WHERE estudiante_cedula = ? OR estudiante_correo = ? OR usuario_id = ?
             ORDER BY fecha_emision DESC`,
            [criterio, criterio, isNaN(criterio) ? -1 : parseInt(criterio, 10)]
        );
        return rows.map(r => ({
            ...r,
            obtuvo_certificado: Boolean(r.obtuvo_certificado),
            entregado: Boolean(r.entregado)
        }));
    },

    // Registrar nuevo certificado en el banco histórico
    create: async (datos) => {
        const {
            codigo_emision,
            usuario_id = null,
            prematricula_id = null,
            estudiante_nombres,
            estudiante_cedula,
            estudiante_correo = null,
            curso_nombre,
            periodo,
            horas_academicas = 40,
            skills = null,
            fecha_emision = new Date().toISOString().split('T')[0],
            obtuvo_certificado = true,
            entregado = false,
            fecha_entrega = null,
            entregado_por = null,
            tipo_documento = 'certificado',
            archivo_url = null,
            observacion = null
        } = datos;

        if (!codigo_emision || !estudiante_nombres || !estudiante_cedula || !curso_nombre || !periodo) {
            throw new Error('Los campos código de emisión, estudiante, cédula, curso y periodo son obligatorios.');
        }

        const [existente] = await db.query('SELECT id FROM certificados WHERE codigo_emision = ?', [codigo_emision]);
        if (existente.length > 0) {
            throw new Error(`El código de emisión '${codigo_emision}' ya se encuentra registrado en el banco de certificados.`);
        }

        const [result] = await db.query(
            `INSERT INTO certificados (
                codigo_emision, usuario_id, prematricula_id, estudiante_nombres,
                estudiante_cedula, estudiante_correo, curso_nombre, periodo,
                horas_academicas, skills, fecha_emision, obtuvo_certificado,
                entregado, fecha_entrega, entregado_por, tipo_documento, archivo_url, observacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
            [
                codigo_emision.trim(),
                usuario_id,
                prematricula_id,
                estudiante_nombres.trim(),
                estudiante_cedula.trim(),
                estudiante_correo ? estudiante_correo.trim() : null,
                curso_nombre.trim(),
                periodo.trim(),
                parseInt(horas_academicas, 10) || 40,
                skills ? skills.trim() : null,
                fecha_emision,
                obtuvo_certificado ? 1 : 0,
                entregado ? 1 : 0,
                entregado ? (fecha_entrega || new Date().toISOString().split('T')[0]) : null,
                entregado ? (entregado_por || 'Ing. Marco Vinicio Ramos') : null,
                tipo_documento || 'certificado',
                archivo_url,
                observacion
            ]
        );

        return await Certificado.findById(result.insertId);
    },

    // Actualizar datos del certificado
    update: async (id, datos) => {
        const cert = await Certificado.findById(id);
        if (!cert) throw new Error('Certificado no encontrado.');

        const campos = [];
        const params = [];

        const permitidos = [
            'estudiante_nombres', 'estudiante_cedula', 'estudiante_correo',
            'curso_nombre', 'periodo', 'horas_academicas', 'skills',
            'fecha_emision', 'obtuvo_certificado', 'entregado', 'fecha_entrega',
            'entregado_por', 'tipo_documento', 'archivo_url', 'observacion'
        ];

        for (const k of permitidos) {
            if (datos[k] !== undefined) {
                campos.push(`${k} = ?`);
                params.push(datos[k]);
            }
        }

        if (campos.length === 0) return cert;

        params.push(id);
        await db.query(`UPDATE certificados SET ${campos.join(', ')} WHERE id = ?`, params);
        return await Certificado.findById(id);
    },

    // Marcar como entregado o retirar entrega
    marcarEntrega: async (id, { entregado, fecha_entrega, entregado_por }) => {
        const cert = await Certificado.findById(id);
        if (!cert) throw new Error('Certificado no encontrado en el banco.');

        const esEntregado = entregado === true || entregado === 'true' || entregado === 1 || entregado === '1';
        const fEntrega = esEntregado ? (fecha_entrega || new Date().toISOString().split('T')[0]) : null;
        const respEntrega = esEntregado ? (entregado_por || 'Ing. Marco Vinicio Ramos (Coordinador CISCO)') : null;

        await db.query(
            'UPDATE certificados SET entregado = ?, fecha_entrega = ?, entregado_por = ? WHERE id = ?',
            [esEntregado ? 1 : 0, fEntrega, respEntrega, id]
        );

        return await Certificado.findById(id);
    },

    // Métricas del Banco Histórico
    getEstadisticas: async () => {
        const [totalRows] = await db.query('SELECT COUNT(*) AS total FROM certificados');
        const [entregadosRows] = await db.query('SELECT COUNT(*) AS total FROM certificados WHERE entregado = 1');
        const [pendientesRows] = await db.query('SELECT COUNT(*) AS total FROM certificados WHERE entregado = 0');
        const [horasRows] = await db.query('SELECT COALESCE(SUM(horas_academicas), 0) AS total FROM certificados');
        const [cursosRows] = await db.query('SELECT COUNT(DISTINCT curso_nombre) AS total FROM certificados');

        return {
            total_banco: totalRows[0].total,
            entregados: entregadosRows[0].total,
            pendientes: pendientesRows[0].total,
            total_horas: parseInt(horasRows[0].total, 10),
            cursos_distintos: cursosRows[0].total
        };
    },

    // Generar datos formateados para Constancia Institucional de Aprobación
    generarConstancia: async (id) => {
        const cert = await Certificado.findById(id);
        if (!cert) throw new Error('Certificado no encontrado en el banco histórico.');

        const hoy = new Date();
        const fechaTexto = hoy.toLocaleDateString('es-EC', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });

        return {
            numero_oficio: `ESPOCH-FIE-CISCO-${cert.periodo}-${String(cert.id).padStart(4, '0')}`,
            institucion: 'ESCUELA SUPERIOR POLITÉCNICA DE CHIMBORAZO',
            facultad: 'FACULTAD DE INFORMÁTICA Y ELECTRÓNICA',
            unidad: 'ACADEMIA LOCAL CISCO NETWORKING ACADEMY - LAB. CISCO',
            fecha_emision_documento: fechaTexto,
            estudiante: {
                nombres: cert.estudiante_nombres,
                cedula: cert.estudiante_cedula,
                correo: cert.estudiante_correo
            },
            curso: {
                nombre: cert.curso_nombre,
                periodo: cert.periodo,
                horas_academicas: cert.horas_academicas,
                skills: cert.skills ? cert.skills.split(',').map(s => s.trim()) : []
            },
            certificacion: {
                codigo_emision: cert.codigo_emision,
                fecha_emision_original: cert.fecha_emision,
                obtuvo_certificado: cert.obtuvo_certificado,
                estado_entrega: cert.entregado ? 'ENTREGADO FORMALMENTE' : 'DISPONIBLE EN BANCO HISTÓRICO',
                fecha_entrega: cert.fecha_entrega,
                entregado_por: cert.entregado_por || 'Ing. Marco Vinicio Ramos Valencia'
            },
            cuerpo_texto: `La Academia Local Cisco Networking Academy de la Escuela Superior Politécnica de Chimborazo (ESPOCH), a través de la Facultad de Informática y Electrónica (FIE), CERTIFICA que el/la estudiante ${cert.estudiante_nombres}, portador(a) de la cédula de ciudadanía N° ${cert.estudiante_cedula}, CUMPLIÓ Y APROBÓ SATISFACTORIAMENTE todos los requerimientos académicos, teóricos y prácticos correspondientes al curso "${cert.curso_nombre}", con una intensidad horaria de ${cert.horas_academicas} horas pedagógicas en el periodo lectivo ${cert.periodo}.\n\nSe deja constancia expresa de que el certificado oficial original con Identificador de Emisión ${cert.codigo_emision} se encuentra debidamente asentado y validado en el Banco de Certificaciones de la Academia Cisco - ESPOCH, constando como ${cert.entregado ? 'ENTREGADO al interesado' : 'REGISTRADO en custodia digital institucional'}.\n\nSe expide el presente informe de certificación para los fines académicos o legales que el interesado estime pertinentes.`,
            firmas: [
                {
                    nombre: 'Ing. Marco Vinicio Ramos Valencia, Mgs.',
                    cargo: 'Coordinador Academia Cisco / Custodio Laboratorio Cisco',
                    institucion: 'FIE - ESPOCH'
                },
                {
                    nombre: 'Dr. Washington Luna, PhD.',
                    cargo: 'Decano / Director de Carrera',
                    institucion: 'FIE - ESPOCH'
                }
            ]
        };
    }
};

module.exports = Certificado;
