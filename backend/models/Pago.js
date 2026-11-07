const db = require('../config/database');

const Pago = {
    // Registrar un nuevo pago (asociado a una conexión de transacción o al pool)
    create: async ({ prematricula_id, tipo, monto, comprobante, estado = 'pendiente', observacion = null }, connection = null) => {
        const client = connection || db;
        const [result] = await client.query(
            `INSERT INTO pagos (prematricula_id, tipo, monto, comprobante, estado, observacion)
             VALUES (?, ?, ?, ?, ?, ?)`,
            [prematricula_id, tipo, parseFloat(monto), comprobante ? comprobante.trim() : null, estado, observacion]
        );

        return {
            id: result.insertId,
            prematricula_id,
            tipo,
            monto: parseFloat(monto),
            comprobante,
            estado,
            observacion
        };
    },

    // Obtener todos los pagos de una pre-matrícula
    findByPrematricula: async (prematricula_id) => {
        const [rows] = await db.query(
            `SELECT id, prematricula_id, tipo, monto, comprobante, estado, observacion, created_at
             FROM pagos
             WHERE prematricula_id = ?
             ORDER BY created_at ASC`,
            [prematricula_id]
        );
        return rows.map(r => ({ ...r, monto: parseFloat(r.monto) }));
    },

    // Buscar pago por ID
    findById: async (id) => {
        const [rows] = await db.query('SELECT * FROM pagos WHERE id = ?', [id]);
        if (rows.length === 0) return null;
        return { ...rows[0], monto: parseFloat(rows[0].monto) };
    },

    // Actualizar estado de verificación de un pago (aprobado o rechazado por administración)
    updateEstado: async (id, estado, observacion = null, connection = null) => {
        const client = connection || db;
        const validEstados = ['pendiente', 'verificado', 'rechazado'];
        if (!validEstados.includes(estado)) {
            throw new Error('Estado de pago no válido');
        }

        await client.query(
            'UPDATE pagos SET estado = ?, observacion = ? WHERE id = ?',
            [estado, observacion, id]
        );

        return await Pago.findById(id);
    },

    // Listar todos los pagos en estado pendiente para auditoría del administrador
    findPendientes: async () => {
        const sql = `
            SELECT 
                pg.id,
                pg.prematricula_id,
                pg.tipo,
                pg.monto,
                pg.comprobante,
                pg.estado,
                pg.observacion,
                pg.created_at,
                u.nombres AS estudiante_nombre,
                u.correo AS estudiante_correo,
                u.cedula AS estudiante_cedula,
                c.nombre AS curso_nombre,
                oc.paralelo,
                p.costo_total,
                p.estado AS prematricula_estado
            FROM pagos pg
            INNER JOIN prematriculas p ON pg.prematricula_id = p.id
            INNER JOIN usuarios u ON p.usuario_id = u.id
            INNER JOIN ofertas_curso oc ON p.oferta_id = oc.id
            INNER JOIN cursos c ON oc.curso_id = c.id
            WHERE pg.estado = 'pendiente'
            ORDER BY pg.created_at ASC
        `;
        const [rows] = await db.query(sql);
        return rows.map(r => ({
            ...r,
            monto: parseFloat(r.monto),
            costo_total: parseFloat(r.costo_total)
        }));
    }
};

module.exports = Pago;
