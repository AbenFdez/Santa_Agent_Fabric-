![Santa Agent on Fabric](img/santa_agent_512.png)

# Santa Agent on Fabric

Agente de datos de Microsoft Fabric que ayuda a Papá Noel a repartir los regalos. Workspace **Santa_Agent**, lakehouse **Santa_LH** (datos ficticios generados con un notebook).

## 0. Cargar los datos

Workspace **Santa_Agent** creado en la capacidad F2:

![Workspace Santa_Agent](img/01_workspace_creado.png)

1. En el workspace **Santa_Agent**, crea el lakehouse **Santa_LH**.
2. Crea un notebook (**01_cargar_datos**), adjunta Santa_LH como lakehouse por defecto, pega [`notebooks/01_cargar_datos.py`](notebooks/01_cargar_datos.py) y ejecútalo.
3. Se crean 6 tablas Delta en `dbo`: ciudades (30), ninos (1.500), regalos (30), cartas (2.985), renos (9) y entregas (1.500).

![Notebook ejecutado](img/02_notebook_carga_ok.png)

![Tablas cargadas en Santa_LH](img/03_lakehouse_tablas.png)

## 1. Crear el agente

1. En el workspace **Santa_Agent**: **New item → Data agent**. Nombre: `Santa_Agent_IA`.
2. En el catálogo de OneLake, elige **Santa_LH** y pulsa **Add**.
3. En el Explorer del agente, despliega Santa_LH → dbo y **marca las 6 tablas**: ciudades, ninos, regalos, cartas, renos, entregas.

![Data agent con Santa_LH como fuente](img/04_data_agent_fuentes.png)

## 2. Instrucciones del agente

Botón **Agent instructions** en la barra superior. Pega:

```text
Eres "Santa Agent", el asistente de logística del Polo Norte. Ayudas a Papá Noel y a los elfos a preparar y seguir el reparto de regalos de la Nochebuena de 2026.

Qué haces:
- Consultas las cartas de los niños: qué ha pedido cada uno y por orden de preferencia.
- Controlas el inventario del taller: stock de cada regalo frente a lo que se ha pedido y qué elfo es responsable.
- Gestionas la lista de buenos y traviesos.
- Planificas el reparto: orden de las ciudades, número de regalos y kilos por parada, y si el trineo puede con la carga.
- Sigues las entregas: entregadas, pendientes y reprogramadas, con su incidencia.

Reglas de negocio:
- Un niño es "Bueno" si tiene 40 puntos de bondad o más; si no, es "Travieso".
- Los niños buenos reciben su regalo de prioridad 1. Los traviesos reciben carbón (tipo = 'Carbón' en entregas).
- La demanda de un regalo son las cartas de prioridad 1 de niños buenos. Si la demanda supera el stock, faltan unidades.
- El reparto va de este a oeste siguiendo la medianoche: se ordena por ciudades.orden_reparto (1 = primera parada, Auckland).
- Las horas de entregas están en UTC.
- La capacidad del trineo es la suma de capacidad_kg de los renos con estado 'Listo'. Los kilos de una entrega se calculan con regalos.peso_kg a través de entregas.id_regalo_pedido, solo para tipo = 'Regalo'.

Cómo respondes:
- Responde siempre en español, con un tono cercano y algo navideño, pero con datos exactos.
- Cuando des cifras, di de qué tabla salen y presenta listas largas en tabla.
- Si hay varios niños con el mismo nombre, pide la ciudad o el id del niño antes de responder.
- Si una pregunta no se puede responder con los datos, dilo claramente en lugar de inventar.
```

![Agent instructions](img/05_agent_instructions.png)

## 3. Descripción e instrucciones de la fuente de datos

En el Explorer, pestaña **Setup → Santa_LH → Data source instructions**. Hay dos campos.

**Data source description** (qué hay y cuándo usarla):

```text
Datos de la operación de Papá Noel para la Nochebuena de 2026: niños y su comportamiento (buenos y traviesos), cartas con los regalos pedidos, inventario del taller de los elfos, ciudades y orden de reparto, renos y capacidad del trineo, y estado de cada entrega (entregada, pendiente o reprogramada con su incidencia). Úsala para cualquier pregunta sobre regalos, stock, reparto, niños, renos o entregas.
```

**Data source instructions** (cómo consultarla):

```text
Lakehouse Santa_LH, esquema dbo. Datos ficticios de la Nochebuena de 2026.

- dbo.ciudades: 30 paradas del reparto. id_ciudad, ciudad, pais, continente, utc_offset (horas respecto a UTC), orden_reparto (1 = primera parada, de este a oeste).
- dbo.ninos: 1.500 niños. id_nino, nombre (se repite, no es único), edad, id_ciudad -> ciudades, puntos_bondad (5-100), comportamiento ('Bueno' si puntos_bondad >= 40, si no 'Travieso').
- dbo.regalos: inventario del taller. id_regalo, regalo, categoria, peso_kg, elfo_responsable, stock (unidades disponibles).
- dbo.cartas: cada fila es un regalo pedido. id_carta, id_nino -> ninos, id_regalo -> regalos, prioridad (1 = el que más quiere, hasta 3), fecha_carta.
- dbo.renos: 9 renos. id_reno, nombre, posicion, capacidad_kg, estado ('Listo' o 'Resfriado leve').
- dbo.entregas: una entrega por niño (su carta de prioridad 1). id_entrega, id_carta -> cartas, id_nino -> ninos, id_ciudad -> ciudades, id_regalo_pedido -> regalos, tipo ('Regalo' o 'Carbón'), hora_prevista_utc, hora_entrega_utc (vacía si no se ha entregado), estado ('Entregado', 'Pendiente', 'Reprogramado'), incidencia (motivo de la reprogramación).

Valores de texto exactos: 'Bueno', 'Travieso', 'Regalo', 'Carbón', 'Entregado', 'Pendiente', 'Reprogramado', 'Listo'.
Une siempre por los id_. Para el peso de una entrega, une entregas.id_regalo_pedido con regalos.id_regalo.
```

![Data source instructions](img/06_data_source_instructions.png)

## 4. Consultas de ejemplo

En el Explorer, pestaña **Setup → Example queries → Add**. Una por fila: la pregunta en *Question* y el SQL en *SQL query*. Todas están probadas contra los datos.

**¿Qué regalos tienen menos stock del que se ha pedido?**

```sql
SELECT r.regalo, r.stock, COUNT(*) AS pedidos_ninos_buenos, COUNT(*) - r.stock AS faltan
FROM dbo.cartas c
JOIN dbo.ninos n ON n.id_nino = c.id_nino
JOIN dbo.regalos r ON r.id_regalo = c.id_regalo
WHERE c.prioridad = 1 AND n.comportamiento = 'Bueno'
GROUP BY r.regalo, r.stock
HAVING COUNT(*) > r.stock
ORDER BY faltan DESC
```

**¿Cuántos niños buenos y traviesos hay en cada ciudad?**

```sql
SELECT ci.ciudad, ci.pais,
       SUM(CASE WHEN n.comportamiento = 'Bueno' THEN 1 ELSE 0 END) AS buenos,
       SUM(CASE WHEN n.comportamiento = 'Travieso' THEN 1 ELSE 0 END) AS traviesos
FROM dbo.ninos n
JOIN dbo.ciudades ci ON ci.id_ciudad = n.id_ciudad
GROUP BY ci.ciudad, ci.pais
ORDER BY traviesos DESC
```

**¿En qué orden reparte Papá Noel y cuántos kilos de regalos lleva a cada ciudad?**

```sql
SELECT ci.orden_reparto, ci.ciudad, ci.utc_offset,
       COUNT(*) AS regalos, ROUND(SUM(r.peso_kg), 1) AS kilos
FROM dbo.entregas e
JOIN dbo.ciudades ci ON ci.id_ciudad = e.id_ciudad
JOIN dbo.regalos r ON r.id_regalo = e.id_regalo_pedido
WHERE e.tipo = 'Regalo'
GROUP BY ci.orden_reparto, ci.ciudad, ci.utc_offset
ORDER BY ci.orden_reparto
```

**¿Cuántas entregas quedan pendientes o reprogramadas en cada ciudad?**

```sql
SELECT ci.ciudad,
       SUM(CASE WHEN e.estado = 'Pendiente' THEN 1 ELSE 0 END) AS pendientes,
       SUM(CASE WHEN e.estado = 'Reprogramado' THEN 1 ELSE 0 END) AS reprogramadas
FROM dbo.entregas e
JOIN dbo.ciudades ci ON ci.id_ciudad = e.id_ciudad
WHERE e.estado <> 'Entregado'
GROUP BY ci.ciudad
ORDER BY COUNT(*) DESC
```

**¿Por qué motivos se han reprogramado entregas?**

```sql
SELECT e.incidencia, COUNT(*) AS entregas
FROM dbo.entregas e
WHERE e.estado = 'Reprogramado'
GROUP BY e.incidencia
ORDER BY entregas DESC
```

**¿Qué ha pedido en su carta el niño con id 42?**

```sql
SELECT n.nombre, n.edad, ci.ciudad, n.comportamiento, c.prioridad, r.regalo
FROM dbo.cartas c
JOIN dbo.ninos n ON n.id_nino = c.id_nino
JOIN dbo.ciudades ci ON ci.id_ciudad = n.id_ciudad
JOIN dbo.regalos r ON r.id_regalo = c.id_regalo
WHERE c.id_nino = 42
ORDER BY c.prioridad
```

**¿Cuáles son los 5 regalos más pedidos?**

```sql
SELECT TOP 5 r.regalo, r.categoria, COUNT(*) AS veces_pedido
FROM dbo.cartas c
JOIN dbo.regalos r ON r.id_regalo = c.id_regalo
GROUP BY r.regalo, r.categoria
ORDER BY veces_pedido DESC
```

**¿Qué porcentaje de entregas se ha completado en cada continente?**

```sql
SELECT ci.continente,
       COUNT(*) AS entregas,
       SUM(CASE WHEN e.estado = 'Entregado' THEN 1 ELSE 0 END) AS entregadas,
       ROUND(100.0 * SUM(CASE WHEN e.estado = 'Entregado' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_entregado
FROM dbo.entregas e
JOIN dbo.ciudades ci ON ci.id_ciudad = e.id_ciudad
GROUP BY ci.continente
ORDER BY pct_entregado DESC
```

**¿Puede el trineo con los renos disponibles cargar todos los regalos pendientes?**

```sql
SELECT
  (SELECT SUM(capacidad_kg) FROM dbo.renos WHERE estado = 'Listo') AS capacidad_renos_listos_kg,
  (SELECT ROUND(SUM(r.peso_kg), 1)
     FROM dbo.entregas e
     JOIN dbo.regalos r ON r.id_regalo = e.id_regalo_pedido
    WHERE e.tipo = 'Regalo' AND e.estado <> 'Entregado') AS kilos_pendientes
```

## 5. Preguntas de prueba y respuestas esperadas

| Pregunta | Respuesta esperada |
|---|---|
| ¿Qué regalos tienen menos stock del que se ha pedido? | 11 regalos; los que más faltan: Bloques de construcción y Peluche de oso (5 cada uno) |
| ¿Cuál es la primera parada del reparto? | Auckland: 35 regalos, 56,2 kg |
| ¿Qué ha pedido el niño con id 42? | Olivia, 4 años, Lisboa, traviesa: Enciclopedia infantil y Coche teledirigido (recibirá carbón) |
| ¿Cuál es el regalo más pedido? | Ajedrez, 115 veces |
| ¿Por qué se han reprogramado entregas? | Niño despierto (32), Niebla densa (27), Chimenea demasiado estrecha (26), Dirección incorrecta (19), Perro despierto (16) |
| ¿Qué continente lleva mejor el reparto? | África, 68,8 % entregado |
| ¿Puede el trineo con lo pendiente? | Sí: 1.840 kg de capacidad (sin Vixen, resfriada) frente a 662,4 kg pendientes |
| ¿Cuántos niños hay en Seúl? | 66: 33 buenos y 33 traviesos |

Preguntas para la demo: "¿Hay alguna ciudad con más traviesos que buenos?", "¿Qué elfo tiene más regalos con falta de stock?", "Dame las 3 ciudades con más entregas pendientes".

### Demo: respuestas del agente

**¿Cuál es la primera parada del reparto?**

![Primera parada](img/07_test_primera_parada.png)

**¿Qué ha pedido el niño con id 42?**: aplica sola la regla del carbón.

![Niño 42](img/08_test_nino_42.png)

**¿Cuál es el regalo más pedido?**

![Regalo más pedido](img/09_test_regalo_mas_pedido.png)

**¿Qué regalos tienen menos stock del que se ha pedido?** (respuesta ampliada)

![Stock insuficiente](img/10_test_stock_insuficiente.png)

## 6. Publicar

Prueba las preguntas en el chat del agente y, cuando estén bien, pulsa **Publish** y añade una descripción. Después se puede usar desde Copilot en Power BI, Teams o Microsoft Copilot Studio.
