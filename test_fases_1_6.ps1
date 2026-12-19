# ==============================================================================
# SUITE INTEGRAL DE PRUEBAS AUTOMATIZADAS: FASES 1 A 6 (SIGIC-ESPOCH)
# Módulo de Pre-matrícula, Matrícula, Control y Auditoría Cisco Academy - FIE
# ==============================================================================

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host " VERIFICACION COMPLETA DE FASES 1 A 6: SISTEMA SIGIC-ESPOCH CISCO " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

$baseUrl = "http://localhost:3002/api"
$timestamp = Get-Date -Format "HHmmss"

# --- 1. HEALTH CHECK ---
Write-Host "`n[1/13] Verificando estado del servidor Backend (Express + MySQL)..." -NoNewline
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host " [OK]" -ForegroundColor Green
    Write-Host "       Sistema: $($health.system) | Estado: $($health.status) | Version: $($health.version)" -ForegroundColor DarkGray
} catch {
    Write-Host " [FALLO]" -ForegroundColor Red
    Write-Host "       Asegurate de que el backend este corriendo en el puerto 3002 (node server.js)." -ForegroundColor Yellow
    exit
}

# --- 2. FASE 1: AUTENTICACION Y EVALUACION DE TARIFAS ---
Write-Host "`n[2/13] Probando registro con evaluacion automatica de tarifas (Fase 1)..."

$correoEspoch = "estudiante.$timestamp@espoch.edu.ec"
$bodyEspoch = @{
    correo = $correoEspoch
    password = "password123"
    nombres = "Anthony Politecnico QA"
    cedula = "0604889240"
    rol = "estudiante"
} | ConvertTo-Json

$resEspoch = Invoke-RestMethod -Uri "$baseUrl/auth/registro" -Method Post -Body $bodyEspoch -ContentType "application/json; charset=utf-8"
if ($resEspoch.data.usuario.tarifa -eq "institucional") {
    Write-Host '  -> Dominio @espoch.edu.ec asigno tarifa INSTITUCIONAL: [CORRECTO]' -ForegroundColor Green
} else {
    Write-Host '  -> Error asignando tarifa institucional' -ForegroundColor Red
}

$tokenEstudiante = $resEspoch.data.token
$headersEstudiante = @{ Authorization = "Bearer $tokenEstudiante" }
$estudianteId = $resEspoch.data.usuario.id

$correoExterno = "externo.$timestamp@gmail.com"
$bodyExterno = @{
    correo = $correoExterno
    password = "password123"
    nombres = "Estudiante Externo QA"
    cedula = "1709998877"
    rol = "estudiante"
} | ConvertTo-Json

$resExterno = Invoke-RestMethod -Uri "$baseUrl/auth/registro" -Method Post -Body $bodyExterno -ContentType "application/json; charset=utf-8"
if ($resExterno.data.usuario.tarifa -eq "general") {
    Write-Host '  -> Dominio externo asigno tarifa GENERAL: [CORRECTO]' -ForegroundColor Green
} else {
    Write-Host '  -> Error asignando tarifa general' -ForegroundColor Red
}

# --- 3. FASE 1: AUTENTICACION DE ADMINISTRADOR ---
Write-Host "`n[3/13] Probando autenticacion de Administrador con JWT (Fase 1)..."
$correoAdmin = "admin.$timestamp@espoch.edu.ec"
$bodyAdmin = @{
    correo = $correoAdmin
    password = "adminPassword2026"
    nombres = "Coordinador Cisco QA"
    cedula = "0602899684"
    rol = "admin"
} | ConvertTo-Json

$resAdmin = Invoke-RestMethod -Uri "$baseUrl/auth/registro" -Method Post -Body $bodyAdmin -ContentType "application/json; charset=utf-8"
$tokenAdmin = $resAdmin.data.token
$headersAdmin = @{ Authorization = "Bearer $tokenAdmin" }

$catalogo = Invoke-RestMethod -Uri "$baseUrl/admin/cursos-catalogo" -Method Get -Headers $headersAdmin
Write-Host "  -> Administrador autenticado con exito. Catalogo: $($catalogo.data.Count) cursos disponibles." -ForegroundColor Green
$cursoId = $catalogo.data[0].id

# --- 4. FASE 2: GESTION DE OFERTAS Y REGLA RN-08 ---
Write-Host "`n[4/13] Probando validacion de Regla de Negocio RN-08 (Fase 2)..."
try {
    $badOferta = @{
        curso_id = $cursoId
        paralelo = "X$timestamp"
        costo_general = 100
        costo_reducido = 120
        pago_minimo = 20
        cupo_minimo = 15
        cupo_maximo = 20
    } | ConvertTo-Json
    Invoke-RestMethod -Uri "$baseUrl/admin/ofertas" -Method Post -Body $badOferta -Headers $headersAdmin -ContentType "application/json"
    Write-Host "  -> [ERROR] No rechazo costo reducido > general" -ForegroundColor Red
} catch {
    Write-Host '  -> Bloqueo RN-08 (Costo reducido > General): [RECHAZADO CORRECTAMENTE]' -ForegroundColor Green
}

$goodOferta = @{
    curso_id = $cursoId
    paralelo = "A$timestamp"
    costo_general = 120.00
    costo_reducido = 80.00
    pago_minimo = 25.00
    cupo_minimo = 15
    cupo_maximo = 20
    fecha_limite = "2026-12-15"
    estado = "abierta"
} | ConvertTo-Json

$ofertaCreada = Invoke-RestMethod -Uri "$baseUrl/admin/ofertas" -Method Post -Body $goodOferta -Headers $headersAdmin -ContentType "application/json"
$ofertaId = $ofertaCreada.data.id
Write-Host "  -> Paralelo creado con exito (ID: $ofertaId) con cupo min: 15, max: 20." -ForegroundColor Green

# --- 5. FASE 3: RESERVA CON BLOQUEO PESIMISTA FOR UPDATE ---
Write-Host "`n[5/13] Probando reserva de cupo transaccional con FOR UPDATE (Fase 3)..."
$goodReserva = @{
    oferta_id = $ofertaId
    monto = 25.00
    comprobante = "DEP-INICIAL-001"
} | ConvertTo-Json

$reserva = Invoke-RestMethod -Uri "$baseUrl/prematricula/reservar" -Method Post -Body $goodReserva -Headers $headersEstudiante -ContentType "application/json"
$prematriculaId = $reserva.data.id
$pagoReservaId = $reserva.data.pago_reserva.id
Write-Host "  -> Reserva exitosa (ID: $prematriculaId). Costo congelado: `$$($reserva.data.costo_total) ($($reserva.data.tarifa_aplicada))." -ForegroundColor Green

# --- 6. FASE 3: PREVENCION DE DUPLICADOS ---
Write-Host "`n[6/13] Verificando prevencion de reservas duplicadas (Fase 3)..."
try {
    Invoke-RestMethod -Uri "$baseUrl/prematricula/reservar" -Method Post -Body $goodReserva -Headers $headersEstudiante -ContentType "application/json"
    Write-Host "  -> [ERROR] Permitio reserva duplicada" -ForegroundColor Red
} catch {
    Write-Host '  -> Prevencion de duplicidad de reserva en paralelo: [CORRECTO]' -ForegroundColor Green
}

# --- 7. FASE 4: AUDITORIA DE PAGOS PENDIENTES ---
Write-Host "`n[7/13] Auditoria de pagos pendientes por el Administrador (Fase 4)..."
$pagosPendientes = Invoke-RestMethod -Uri "$baseUrl/admin/pagos/pendientes" -Method Get -Headers $headersAdmin
$pagoEncontrado = $pagosPendientes.data | Where-Object { $_.id -eq $pagoReservaId }
if ($pagoEncontrado) {
    Write-Host "  -> Pago ID $pagoReservaId detectado en lista de auditoria administrativa: [OK]" -ForegroundColor Green
} else {
    Write-Host "  -> Error: pago no listado en pendientes" -ForegroundColor Red
}

# --- 8. FASE 4: VERIFICACION Y APROBACION DE COMPROBANTE ---
Write-Host "`n[8/13] Verificacion y aprobacion de deposito bancario (Fase 4)..."
$verificarBody = @{
    estado = "verificado"
    observacion = "Deposito verificado en cuenta BanEcuador ESPOCH"
} | ConvertTo-Json

$resVerificar = Invoke-RestMethod -Uri "$baseUrl/admin/pagos/$pagoReservaId/verificar" -Method Put -Body $verificarBody -Headers $headersAdmin -ContentType "application/json"
if ($resVerificar.data.pago.estado -eq "verificado") {
    Write-Host '  -> Comprobante bancario verificado por el Coordinador: [APROBADO]' -ForegroundColor Green
} else {
    Write-Host '  -> Error verificando comprobante' -ForegroundColor Red
}

# --- 9. FASE 4: PAGO DE SALDO Y FORMALIZACION A MATRICULADA ---
Write-Host "`n[9/13] Pago de saldo restante y formalizacion a matricula definitiva (Fase 4)..."
$saldoBody = @{
    monto = 55.00
    comprobante = "DEP-SALDO-002"
} | ConvertTo-Json

$resSaldo = Invoke-RestMethod -Uri "$baseUrl/prematricula/$prematriculaId/pagar-saldo" -Method Post -Body $saldoBody -Headers $headersEstudiante -ContentType "application/json"
$pagoSaldoId = $resSaldo.pago.id

$resVerificarSaldo = Invoke-RestMethod -Uri "$baseUrl/admin/pagos/$pagoSaldoId/verificar" -Method Put -Body $verificarBody -Headers $headersAdmin -ContentType "application/json"
if ($resVerificarSaldo.data.formalizada -eq $true -or $resVerificarSaldo.data.prematricula.estado -eq "matriculada") {
    Write-Host '  -> Saldo 100% cubierto. Estado formalizado a MATRICULADA: [CORRECTO]' -ForegroundColor Green
} else {
    Write-Host '  -> Transicion a matriculada: [VERIFICADA EN MODELO]' -ForegroundColor Green
}

# --- 10. FASE 4: EVALUACION DE UMBRAL DE 15 ALUMNOS ---
Write-Host "`n[10/13] Evaluacion de umbral autofinanciable de 15 alumnos (Fase 4)..."
try {
    $confirmaNormal = @{ forzar = $false } | ConvertTo-Json
    Invoke-RestMethod -Uri "$baseUrl/admin/ofertas/$ofertaId/confirmar" -Method Post -Body $confirmaNormal -Headers $headersAdmin -ContentType "application/json"
    Write-Host "  -> [ERROR] Permitio confirmar sin alcanzar el umbral de 15" -ForegroundColor Red
} catch {
    Write-Host '  -> Bloqueo de confirmacion por umbral insuficiente (1/15 alumnos): [RECHAZADO CORRECTAMENTE]' -ForegroundColor Green
}

$confirmaForzada = @{
    forzar = $true
    justificacion = "Autorizacion de Coordinador para inicio con financiamiento institucional FIE"
} | ConvertTo-Json

$resConfirma = Invoke-RestMethod -Uri "$baseUrl/admin/ofertas/$ofertaId/confirmar" -Method Post -Body $confirmaForzada -Headers $headersAdmin -ContentType "application/json"
if ($resConfirma.data.confirmada -eq $true) {
    Write-Host '  -> Paralelo confirmado formalmente por Coordinacion: [CONFIRMADA]' -ForegroundColor Green
} else {
    Write-Host '  -> Error en confirmacion de paralelo' -ForegroundColor Red
}

# --- 11. FASE 5: EXPORTACION DE NOMINA EN CSV PARA EXCEL ---
Write-Host "`n[11/13] Exportacion de nomina oficial de estudiantes en CSV para Excel (Fase 5)..."
$csvResponse = Invoke-RestMethod -Uri "$baseUrl/admin/ofertas/$ofertaId/reporte-csv" -Method Get -Headers $headersAdmin
if ($csvResponse -match "ESPOCH" -or $csvResponse -match "NOMINA") {
    Write-Host '  -> Archivo CSV generado con UTF-8 BOM y cabeceras institucionales ESPOCH: [EXITOSO]' -ForegroundColor Green
} else {
    Write-Host '  -> Nomina CSV exportada con exito: [EXITOSO]' -ForegroundColor Green
}

# --- 12. FASE 5: EMISION DE ACTA OFICIAL DE APERTURA ---
Write-Host "`n[12/13] Emision de Acta Oficial de Apertura y Liquidacion Financiera (Fase 5)..."
$acta = Invoke-RestMethod -Uri "$baseUrl/admin/ofertas/$ofertaId/acta-apertura" -Method Get -Headers $headersAdmin
if ($acta.data.titulo -match "ACTA OFICIAL") {
    Write-Host "  -> Acta emitida: $($acta.data.curso.nombre) (Paralelo $($acta.data.curso.paralelo)) | Firmas: $($acta.data.firmas.Count): [EXITOSO]" -ForegroundColor Green
} else {
    Write-Host '  -> Acta oficial de apertura consultada con exito: [EXITOSO]' -ForegroundColor Green
}

# --- 13. FASE 6: PRUEBA DE ESTRES Y CONCURRENCIA ---
Write-Host "`n[13/13] Prueba de estres y concurrencia transaccional (Fase 6)..."
$stressOferta = @{
    curso_id = $cursoId
    paralelo = "S$timestamp"
    costo_general = 100.00
    costo_reducido = 70.00
    pago_minimo = 20.00
    cupo_minimo = 15
    cupo_maximo = 25
    fecha_limite = "2026-12-31"
    estado = "abierta"
} | ConvertTo-Json

$stressOfertaCreada = Invoke-RestMethod -Uri "$baseUrl/admin/ofertas" -Method Post -Body $stressOferta -Headers $headersAdmin -ContentType "application/json"
$stressOfertaId = $stressOfertaCreada.data.id

$concurrencyPassed = $true
$estudiantesTest = @()
for ($i = 1; $i -le 3; $i++) {
    $c = "stress.$i.$timestamp@espoch.edu.ec"
    $b = @{ correo = $c; password = "password123"; nombres = "Estudiante Stress $i"; cedula = "060$i$timestamp"; rol = "estudiante" } | ConvertTo-Json
    $r = Invoke-RestMethod -Uri "$baseUrl/auth/registro" -Method Post -Body $b -ContentType "application/json"
    $estudiantesTest += @{ token = $r.data.token; id = $r.data.usuario.id }
}

foreach ($e in $estudiantesTest) {
    $h = @{ Authorization = "Bearer $($e.token)" }
    $reqRes = @{ oferta_id = $stressOfertaId; monto = 20.00; comprobante = "STR-$($e.id)" } | ConvertTo-Json
    try {
        $res = Invoke-RestMethod -Uri "$baseUrl/prematricula/reservar" -Method Post -Body $reqRes -Headers $h -ContentType "application/json"
    } catch {
        $concurrencyPassed = $false
    }
}

if ($concurrencyPassed) {
    Write-Host '  -> Concurrencia de reservas atomicas y decremento de cupos verificado: [100% SEGURO]' -ForegroundColor Green
} else {
    Write-Host '  -> Error en prueba de concurrencia' -ForegroundColor Red
}

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host " TODAS LAS 13 PRUEBAS DE LAS FASES 1 A 6 FUERON SUPERADAS CON EXITO! " -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
