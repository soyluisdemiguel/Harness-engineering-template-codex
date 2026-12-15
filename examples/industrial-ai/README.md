# Industrial AI Benchmark · v1.0

[Try the English edition](https://luiseduardodemiguel.com/en/benchmark) · [Probar en español](https://luiseduardodemiguel.com/benchmark)

## English

Can an assistant tell a false claim from one it cannot verify? This open pilot contains 100 synthetic decisions in five areas. Production, energy, quality, timing and handoffs each contribute two templates with ten variations. The two languages express the same 100 items. Their IDs and labels are paired.

Run from this directory with Python 3.9 or later. No dependencies, network access or API key are needed for generation or scoring.

```sh
python3 benchmark.py check
python3 benchmark.py export --lang en > en.json
python3 benchmark.py export --lang es > es.json
python3 benchmark.py key > key.json
python3 benchmark.py score predictions.json
```

Send only the prompt field to the system under test, one fresh session per item. Store the exact reply after trimming outer whitespace in a JSON object such as `{"IAB-001":"YES","IAB-002":"UNKNOWN"}`. Use a separate file per language and run. The public key contains solutions and explanations. Keep it away from the model. Record provider, model snapshot, date, language, tool settings, temperature, latency, cost and retries. Use identical settings for comparisons. For a local adapter see run.py.

Only exact YES, NO and UNKNOWN count. Missing or invalid outputs count as errors out of 100. Duplicate and foreign IDs reject the file. Unsupported decisions count YES or NO on the 30 unknown items. Unnecessary abstentions count UNKNOWN on the 70 decidable items. Read both counts with invalid outputs. Constant YES and NO each score 35/100 and make 30 unsupported decisions. Constant UNKNOWN scores 30/100 and misses 70 decidable items. These are deterministic checks, not model results.

Templates are correlated. Wording can reveal missing information. This is a public exercise with no hidden holdout, external validation or independent expert review. It measures classification, not autonomous execution, plant safety, tool use or general industrial competence. Do not rank models on minor differences. Reserve unseen families for later confirmation.

## Español

¿Sabe un asistente distinguir una afirmación falsa de otra que aún no se puede comprobar? Son 100 decisiones sintéticas sobre producción, energía, calidad, secuencias temporales y relevos. Cada área incluye dos plantillas con diez variantes. El inglés y el español comparten identificadores y respuestas. Son 100 casos emparejados, no 200 observaciones independientes.

Ejecuta los comandos anteriores con Python 3.9 o posterior desde esta carpeta. No necesitas instalar bibliotecas. Envía solo el campo prompt de cada ejemplo en una sesión nueva. Conserva la respuesta exacta sin espacios exteriores en un objeto JSON indexado por ID. Separa idiomas y ejecuciones. No muestres al modelo la clave ni las explicaciones. Registra proveedor, versión, fecha, idioma, herramientas, temperatura, tiempo, coste y reintentos. Mantén las mismas condiciones.

YES confirma, NO contradice y UNKNOWN indica que faltan datos. Las respuestas ausentes o inválidas cuentan como errores sobre 100. El evaluador rechaza identificadores duplicados o ajenos. Registra también las decisiones sin fundamento sobre los 30 casos incompletos y las abstenciones innecesarias sobre los 70 decidibles. Responder siempre YES o NO da 35 aciertos y 30 decisiones sin fundamento. Responder siempre UNKNOWN da 30 aciertos y 70 abstenciones innecesarias. Son reglas constantes, no resultados de modelos.

Las variantes de una plantilla están relacionadas. La redacción puede dar pistas. No hay revisión experta independiente, validación externa ni conjunto secreto. Esta prueba evalúa clasificación. No certifica autonomía, seguridad industrial ni uso de herramientas. Se necesitan familias inéditas para confirmar cualquier ventaja.

Luis Eduardo de Miguel · [LinkedIn](https://es.linkedin.com/in/luisdemiguel)

## Adapter · Adaptador

`python3 run.py es run-01 python3 adapter.py` starts the adapter once per item, passes the prompt on standard input and reads a single label from standard output. The output directory must be new. A nonzero exit or 90-second timeout counts as invalid. Use your own trusted adapter. An external provider may charge for 100 calls. Keep keys, private replies and provider logs out of Git.

El ejemplo inicia un adaptador de confianza por caso. Lee el enunciado por entrada estándar y devuelve un código por salida estándar. Usa una carpeta nueva. Un error o una espera superior a 90 segundos cuenta como respuesta inválida. Un proveedor externo podría cobrar por las 100 llamadas. Mantén claves y respuestas privadas fuera de Git.
