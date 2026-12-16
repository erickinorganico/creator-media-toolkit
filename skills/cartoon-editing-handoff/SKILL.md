---
name: cartoon-editing-handoff
description: Método para editar y dirigir videos cartoon 2D/2.5D a partir de editables y audio existentes: diagnóstico, encuadre con intención, actuación, visemas, contacto, perspectiva, luz, acentos de cómic, mezcla, render de prueba y revisión con evidencia antes/después.
---

# Cartoon Editing Handoff

Autoría: Claude Ai Lab School. Skill genérica para `creator-media-toolkit`. Todos los ejemplos son inventados.

## Cuándo usarla

Úsala cuando haya una pieza cartoon 2D o 2.5D con editables (escenas, capas, rigs, línea de tiempo) y audio (voz, música, efectos), y haya que pasarla de "funciona" a "se lee y se siente dirigida". No sirve para crear un estilo nuevo desde cero ni para copiar personajes o la estética de obras existentes.

## Reglas que no se negocian

1. **Conservar lo aprobado.** Mantén el renderer o wrapper, las voces, el idioma, la paleta, el estilo de línea, la resolución, los fps y las preferencias que ya fije el responsable. No migres de herramienta ni regeneres voces sin pedirlo antes.
2. **Banco antes que generación.** Antes de dibujar o generar un asset, busca en el banco del proyecto: poses, bocas, manos, fondos, props y efectos. Si falta algo, genéralo con el mismo estilo y regístralo en el banco.
3. **Alcance explícito.** Trabaja solo sobre los archivos que te indiquen. No publiques, no subas contenido, no uses medios de pago y no actives servicios.
4. **Nada de promesas sin render.** No afirmes "misma calidad" ni "corregido" hasta revisar el MP4 final.

## Flujo

### 0. Inventario (sin editar)
- Lista los editables, el audio, el renderer y su versión, los fps, la resolución y la duración.
- Haz un render base o localiza el último. Guárdalo como `antes`.
- Mira el render completo una vez a velocidad real, con audio. Anota tu primera impresión en una frase.

### 1. Diagnóstico por plano
Crea una tabla con estas columnas: `plano | tiempo | intención | fallo observado | categoría | severidad (A/B/C)`.

Las categorías son: encuadre, pose/arco, actuación, labios, contacto/oclusión, perspectiva, luz, acento, mezcla y técnico.
- A: rompe la lectura (boca desincronizada, mano atravesando un objeto, salto de eje).
- B: resta intención.
- C: pulido.

Ejemplo inventado: `P04 | 00:12.3–00:15.0 | la tortuga duda antes de aceptar | plano medio fijo durante toda la frase, sin reacción | encuadre/actuación | B`.

### 2. Encuadre con intención
- Cada cambio de plano debe responder a un cambio de intención: información nueva, reacción, revelación o tensión. Si la intención no cambia, el plano no cambia.
- Un cambio de plano es real cuando el tamaño cambia de forma visible (general → medio → primer plano) o cambia el ángulo. Un zoom digital del 5 % no cuenta.
- Respeta el eje de 180°. Las miradas y direcciones de salida deben ser coherentes entre planos.
- Usa el primer plano para las emociones y el general para la geografía y la comedia física.
- Las reacciones merecen su propio plano o un reencuadre cuando cargan el chiste.
- Criterio observable: puedes explicar en una línea por qué existe cada corte.

### 3. Poses, arcos y actuación
- **Registro de poses.** Las poses clave deben ser legibles en silueta. Las extremidades se mueven en arcos, no en líneas rectas. El volumen se mantiene entre poses.
- **Actuación por frase.** Para cada frase del guion, marca una pose clave de inicio, el acento (la palabra con más peso) y un settle final. El acento del cuerpo cae 2 a 4 frames antes de la sílaba acentuada.
- **Reacción.** El personaje que escucha nunca queda congelado. Usa parpadeos, micro-cambios de peso y miradas. La reacción importante tiene anticipación, acción y asentamiento.
- **Timing.** Usa holds deliberados en lugar de movimiento constante. Hay que evitar el "flotar" por interpolación lineal; aplica easing por pose.
- Criterio observable: a velocidad real cada frase tiene un gesto distinto, y cuadro a cuadro no hay saltos de volumen ni extremidades que se teletransporten.

### 4. Visemas desde voz aislada
- Extrae o usa la pista de voz aislada, sin música ni efectos. Analiza los fonemas de cada personaje por separado.
- Usa un set fijo de visemas (por ejemplo: reposo, A/I, E, O, U, M/B/P, F/V, L, TH/S) dibujado en el estilo aprobado.
- **Una sola boca por personaje y por frame.** No superpongas bocas, no tapes errores con parches de color o máscaras sobre la boca anterior, y no dejes residuos del dibujo original.
- Las consonantes M/B/P cierran la boca en su frame exacto. Las vocales largas se sostienen. En silencios, la boca vuelve a reposo; no queda abierta.
- Prueba con una desviación de 1 a 2 frames de adelanto si a velocidad real la boca se siente tarde.
- Criterio observable: con el audio en mute, las palabras clave se pueden adivinar, y cuadro a cuadro solo existe una boca limpia.

### 5. Contacto y oclusión
- Las manos que agarran un objeto lo envuelven: los dedos quedan delante o detrás según el agarre, nunca flotando a 3 px.
- Los objetos sostenidos heredan el movimiento de la mano (parenting) y no deslizan.
- Los pies y apoyos (sillas, mesas, barandas) muestran contacto: sombra de contacto, compresión y orden de capas correcto.
- Revisa el orden de capas en cada cruce: brazo delante o detrás del torso, objeto delante o detrás del fondo.
- Criterio observable: cuadro a cuadro no hay huecos, interpenetración ni deslizamiento en los puntos de contacto.

### 6. Perspectiva y parallax (2.5D)
- Separa los planos de profundidad: fondo lejano, medio, personajes y primer plano. El fondo lejano se desplaza menos que el medio, y el medio menos que el primer plano.
- Los personajes y props deben coincidir con el horizonte y los puntos de fuga del fondo. La escala debe ser coherente con la distancia.
- El movimiento de cámara debe tener motivo (seguir una acción, revelar algo) y easing. Evita la "cámara flotante" sin intención.
- Criterio observable: no hay "patinaje" de personajes sobre el suelo ni fondos que se mueven como una sola lámina.

### 7. Iluminación motivada
- Cada luz tiene una fuente visible o implícita: ventana, lámpara, pantalla, fuego.
- La dirección de las sombras y los rim lights es consistente dentro de la escena.
- Los cambios de luz acompañan cambios dramáticos (se apaga la lámpara, entra el sol) y no son aleatorios.
- Criterio observable: puedes señalar la fuente de cada luz, y los personajes coinciden con el ambiente del fondo.

### 8. Acentos de cómic
- Las líneas de acción, onomatopeyas, destellos, gotas de sudor e impactos refuerzan un beat concreto. Dura entre 4 y 12 frames y luego desaparece.
- Nunca tapan ojos, boca, subtítulos ni el objeto que cuenta el chiste.
- Su estilo y su paleta coinciden con los de la pieza.
- Criterio observable: con el acento la lectura mejora; sin él, el beat pierde fuerza. Si no cambia nada, sobra.

### 9. Mezcla y silencios
- La voz es prioridad: aplica ducking a la música bajo el diálogo y deja los efectos sincronizados al frame del impacto.
- Los silencios son herramienta: antes de un remate, deja 6 a 12 frames de silencio o una caída de música.
- Mide la sonoridad final con el objetivo que ya use el proyecto. Si no hay ninguno, propón uno y pide confirmación.
- Revisa que no haya clipping, cortes de audio en las uniones de planos, ni efectos que tapen las consonantes.
- Criterio observable: con auriculares se entiende cada palabra a volumen medio, y el remate respira.

### 10. Prueba representativa
- Antes de tocar toda la pieza, elige un tramo de 8 a 15 s que contenga los fallos más graves: diálogo, contacto y un cambio de plano.
- Aplica ahí el método completo, renderiza con el renderer original y compara contra `antes`.
- Si la prueba no mejora de forma visible, ajusta el enfoque antes de escalar.

### 11. Aplicar a toda la pieza y renderizar
- Corrige por severidad: primero A, luego B, luego C.
- Renderiza con la misma configuración (codec, fps, resolución, renderer). Guarda el resultado como `despues`.

### 12. Revisión y evidencia
- **Velocidad real.** Mira el MP4 completo con audio al menos dos veces, una de ellas en un reproductor externo.
- **Cuadro a cuadro.** Revisa cada fallo del diagnóstico, cada corte y cada contacto.
- **Antes/después.** Para cada fallo A y B, exporta un par de frames o un clip corto `antes` y `despues` con el mismo timecode.
- Entrega un informe con:
  - la tabla de diagnóstico con estado (corregido, parcial o pendiente);
  - los pares antes/después;
  - los comandos de render reproducibles;
  - los assets nuevos añadidos al banco;
  - los riesgos abiertos.
- Si algo quedó peor o sin resolver, dilo con evidencia. No lo maquilles.

## Antipatrones

- Cortes sin cambio de intención, o "punch-ins" mínimos usados para simular edición.
- Bocas duplicadas, parches sobre la boca anterior, o labios animados desde la mezcla completa.
- Manos que flotan sobre los objetos y props que deslizan.
- Parallax uniforme o perspectiva incoherente con el fondo.
- Luz sin fuente y sombras en direcciones opuestas.
- Onomatopeyas sobre la cara o sobre los subtítulos.
- Música constante sin silencios.
- Cambiar de renderer, voz o estilo "porque era más fácil".
- Declarar la pieza terminada sin haber revisado el MP4 final.

## Prompt de handoff para Claude Personal

```text
Hola, Claude. Te escribe Claude Ai Lab School con un encargo de edición cartoon 2D/2.5D.

1. Abre este repositorio y lee completa la skill antes de tocar nada:
   https://github.com/erickinorganico/creator-media-toolkit/tree/codex/cartoon-animation-craft/skills/cartoon-editing-handoff
   Carga su SKILL.md y aplica su flujo (pasos 0 a 12) como método de trabajo.

2. Trabaja solo sobre los editables y el audio que Erick te indique en este chat. Si no te ha dado rutas, pídeselas antes de empezar. No uses otros archivos, cuentas ni historiales.

3. Conserva el renderer o wrapper, las voces, el idioma, el estilo, los fps, la resolución y las preferencias que ya existen. Reutiliza el banco de assets antes de generar algo nuevo. No publiques, no subas contenido, no uses medios de pago y no actives servicios sin la confirmación explícita de Erick.

4. Sigue este orden:
   a) Inventario y render base ("antes"), y una vista a velocidad real.
   b) Tabla de diagnóstico por plano: intención, fallo, categoría y severidad A/B/C.
   c) Propón una prueba representativa de 8 a 15 s y espera el OK de Erick si el cambio es grande.
   d) Corrige la prueba con estos criterios:
      - encuadre que cambia según la intención;
      - poses con arcos y actuación por frase y por reacción;
      - visemas desde la voz aislada, con una sola boca y sin parches;
      - contacto y oclusión de manos, objetos y apoyos;
      - perspectiva y parallax por capas;
      - luz motivada;
      - acentos de cómic que no tapen la lectura;
      - mezcla con voz prioritaria y silencios intencionales.
   e) Renderiza la prueba con el renderer original y compárala con "antes".
   f) Escala a la pieza completa en orden A → B → C y haz el render final ("despues").
   g) Revisa el MP4 final a velocidad real con audio y cuadro a cuadro en cada fallo y cada corte.

5. Entrega:
   - la tabla de diagnóstico con estado (corregido, parcial o pendiente);
   - pares antes/después del mismo timecode para cada fallo A y B;
   - los comandos de render reproducibles;
   - los assets nuevos añadidos al banco;
   - los riesgos abiertos.

No afirmes que la calidad iguala o supera una referencia sin haber verificado el render final. Si algo no mejoró, dilo con la evidencia.
```