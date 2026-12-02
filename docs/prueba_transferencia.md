# Prueba de transferencia

Fecha: 2026-12-02
Lector: Revisor en simulacion en limpio de transferencia, Windows 11
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: 7d0d1a1252fe

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 34 | 2 | no cumple |
| 2 | 18 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | usar la API | Probo /lotes/LOT-1009 y recibio 404. No sabia que lotes simulados existen. | documentacion | Tabla de lotes simulados en docs/api.md y listado explicito en README.md. | resuelta |
| T-02 | 1 | usar la API | No entendio la diferencia entre modelo y modelo_activo en /salud. | documentacion | Tabla con el significado de los campos de /salud en docs/api.md. | resuelta |
| T-03 | 1 | usar la API | En Windows PowerShell, curl no acepto el cuerpo JSON. | entorno | Un ejemplo en Python de una linea junto a cada curl en docs/api.md. | resuelta |
| T-04 | 1 | probar un error | Arranco con MODELO=real sin clave, recibio 503 y no hallo ese estado documentado en docs/api.md. | documentacion | El 503 se declara en /salud, /health y /consultar con los ejemplos E-08 y E-09. | resuelta |
| T-05 | 1 | hacer preguntas | Pregunto "pesticide residue limit for table grapes in Europe" y el servicio no encontro respuesta. | producto | Se declara como limitacion: solo reconoce palabras clave fitosanitarias en espanol. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto "¿Qué tolerancia aplica a mi exportación agrícola?" sin nombrar ingrediente ni especie y no hubo respuesta. | producto | Es la misma limitacion: no resuelve sinonimos genericos sin terminos clave del corpus. | declarada |
