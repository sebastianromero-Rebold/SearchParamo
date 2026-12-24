# Páramo Presenta · Radar de búsquedas en Colombia

Dashboard de demanda de búsqueda en Google (Colombia) para Páramo Presenta, las promotoras con las que compite, sus festivales y giras, y el mercado de conciertos.

**Dashboard:** https://sebastianromero-rebold.github.io/SearchParamo/
**Datos:** los CSV de `data/`. No usa Google Sheets.

## Capítulos
1. **Páramo Presenta:** marca y variantes. "paramo" a secas no se cuenta (es el ecosistema).
2. **Competencia:** la lista inicial y otras promotoras, marcadas con `*`. Breakfast Live incluye a Breakfast Club y TBL Live. De Ricardo Leyva solo se siguen su productora y sus conciertos.
3. **Festivales y giras:** Estéreo Picnic, Cordillera, EDC Colombia, Baum (`*`) y las giras de Bunbury, Fuerza Regida, Arcángel, Silvana Estrada, Calvin Harris, Babymonster, Beéle y Andrés Cepeda. `tipo` separa el nombre del artista (`nombre`) de la intención de ir (`concierto`).
4. **Mercado de conciertos:** agenda, boletería, escenarios, festivales y géneros.

## Share of Search
Búsquedas de Páramo ÷ (Páramo + promotoras), mes a mes, con todas o solo con la lista inicial. Festivales y giras tienen su propia base.

## Qué hay que saber de los datos
- Fuente: Planificador de palabras clave de Google Ads. Cifras **mensuales** y redondeadas.
- `config/seguimiento.json` congela las keywords seguidas. Para volver a elegirlas, se borra ese archivo.
- Los meses que Google deja de ofrecer se conservan desde `data/datos.csv`. Las variantes con la misma serie se cuentan una vez.
- `config/canales.json` es una foto **manual y fechada** de los anuncios activos en Meta y de los canales de cada promotora. Al revisarla, actualizar también `fecha`.

## Actualización
**Antes de publicar:** ejecutar `git status`. Si faltan archivos (`app.js`, `config.js`, `scripts/`), detenerse: nunca subir esas eliminaciones. Agregar los archivos uno por uno.

1. Consultar el Planificador (solo lectura) con los lotes de `config/lotes.json`: Colombia, español, todo el histórico. `scripts/planificador.js` ayuda a recorrerlos.
2. `python -X utf8 -I scripts/procesar.py <carpeta_csv> .`
3. Actualizar `REVISADO` en `config.js` y publicar `data/`.
