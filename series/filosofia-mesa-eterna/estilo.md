# Estilo visual — FILOSOFÍA: La mesa eterna de las ideas

> **PROPUESTA del director de arte (2026-12-01), pendiente de aprobación del productor (punto de aprobación 1).**
> El detalle técnico que leen las herramientas está en `estilo.json`. Este documento lo explica para personas
> y presenta **dos alternativas** listas para cambiar si el productor lo prefiere.

---

## 1. Estilo principal recomendado: «Claroscuro de la llama» (óleo cinematográfico)

**En una frase:** cada imagen parece un fotograma de un documental histórico de cine pintado al óleo: figuras
realistas que emergen de la oscuridad a la luz de una sola llama, con grano de película y pincelada fina.

### Por qué este estilo
- **Sostiene 190 episodios.** La pintura unifica lo que la fotografía separa: un visir egipcio, un ministro chino,
  una fábrica de 1840 y una metrópoli digital pueden convivir con «la misma mano». La pincelada y la luz son
  la firma, no la época.
- **Es honesto como documental.** Casi ningún invitado de las primeras temporadas tiene retrato fiable (biblia R15).
  Un óleo se lee como *reconstrucción*, no como «foto de época»: no engaña al espectador sobre lo que sabemos.
- **La llama ya es un cuadro tenebrista.** Una mesa infinita, una sola luz pequeña y la negrura alrededor son el
  terreno natural del claroscuro. La firma visual de la serie (R2) es también la firma del estilo.
- **Se lee en un móvil.** Fondo oscuro, sujeto iluminado, una sola fuente de luz: el contraste más alto posible
  con la menor cantidad de elementos. La imagen funciona en miniatura.
- **Esconde los defectos de la generación.** Una pincelada controlada y el grano disimulan las pequeñas
  incoherencias de un generador de imágenes mejor que el fotorrealismo, donde todo error parece «falso».

### Las tres capas de luz (regla de oro del estilo)
1. **La llama** (luz principal, cálida dorada, nunca naranja): ilumina la madera, la silla presente, el rostro y las
   manos del invitado y los objetos cercanos. Es siempre el punto más brillante **sobre la mesa**.
2. **La oscuridad fría** (relleno azul muy tenue): no se ve como luz, pero da forma al lado en sombra y deja un
   filo frío en cabezas, hombros, telas y respaldos. Gracias a ella las siluetas oscuras (Hammurabi, Guan Zhong)
   no se funden con el negro y los blancos no se vuelven naranjas.
3. **El mundo de la época** (R11), sólo al fondo: conserva su propia luz (sol del Nilo, luna de Ur, polvo de loess,
   LED), pero más brumoso y con menos contraste que la mesa, como visto a través de una distancia. Entre la mesa
   y el mundo hay **siempre un anillo de oscuridad**: el charco de luz de la llama nunca toca el paisaje.

Con esta jerarquía el mundo puede cambiar por completo de un episodio a otro (del oro egipcio al gris industrial)
sin romper la unidad: la mesa, la llama y el anillo de oscuridad son idénticos en los 190 episodios.

### Paleta
| Capa | Colores | Regla |
|---|---|---|
| Base fija (toda la serie) | negro azulado, sombras ámbar-tierra, roble casi negro, oro de la llama | no cambia nunca |
| Pieles | toda la gama humana, natural | nunca aclarar ni oscurecer (RD10) |
| Blancos y cremas | blanco marfil limpio / crema pergamino | siempre distinguibles entre sí |
| Acentos de vestuario | turquesa, lapislázuli, cornalina, carmesí, cúrcuma, bermellón, jade | únicos colores saturados junto a la llama |
| Mundos de época | la paleta de su lugar y hora | atenuada por bruma y distancia; nunca más saturada que el invitado |

### Blancos y cremas bajo la llama (respuesta al aviso del diseñador de personajes)
La luz cálida tiende a volver iguales todos los blancos (Ptahhotep, Amenemope, Zaratustra, Pitágoras, Solón y los
quitones griegos) y todos los cremas (Enheduanna, Maitreyi, Uddalaka). El estilo lo resuelve con cinco capas:
1. **Balance de blancos neutro sobre la llama:** la llama se pinta dorada, pero lo blanco que ilumina sigue siendo
   blanco marfil. El calor vive en la madera, la piel y la transición a la sombra, no en las telas.
2. **Filo frío desde la oscuridad:** el lado en sombra de una tela blanca es azulado, no marrón: el ojo la lee blanca.
3. **Material distinto para cada blanco** (ajustado en `personajes.json`, ver §5):
   | Personaje | Blanco | Material y lectura |
   |---|---|---|
   | Ptahhotep | blanco blanqueado brillante | lino nítido, trama fina visible, sin plisar |
   | Amenemope | blanco translúcido | lino plisado semitransparente sobre faldellín opaco |
   | Pitágoras | blanco brillante total | lino con pliegues pesados y suaves, cubre ambos hombros + turbante |
   | Zaratustra | blanco tiza mate | lana gruesa y mate, con pantalones y botas |
   | Enheduanna | crema marfil cálido | lana vellosa en volantes (cada volante deja una línea de sombra) |
   | Maitreyi | crema cálido mate | algodón suave + borde índigo sobre la cabeza |
   | Uddalaka | crudo gris-beige | algodón sin teñir, mate, dominado por la piel de antílope |
   | Ipuur | beige arena | lino crudo basto (ya no es «blanco») |
4. **Silueta y cabeza** (ya fijadas por el diseñador): peluca negra / turbante / pelo suelto / cabeza rapada /
   gorro de ala enrollada / paño sobre la cabeza. En penumbra, la silueta identifica antes que el color.
5. **Un acento de color por personaje** (turquesa, rojo, lapislázuli, índigo…) que sigue saturado con poca luz.

### Textura
Óleo digital de pincelada fina y controlada: nítido en rostros, ojos, manos y objetos clave; más suelto en fondos y
en la oscuridad. Grano de película sutil en toda la imagen y un leve diente de lienzo. Los materiales se distinguen
al tacto: lino, lana vellosa, algodón, seda con brillo, barro, piedra gastada, madera vieja, bronce.

### Composición y cámara (16:9 y 9:16)
- **Un sujeto claro por imagen** y una silueta que se entienda en miniatura (prueba: ¿se lee a 3 cm de ancho?).
- **16:9 (YouTube):** eje de la mesa en horizontal; pasado a la izquierda, futuro a la derecha (R3); la llama
  siempre entre la cámara y la silla presente. Cámara frontal a la altura de los ojos de quien está sentado,
  desde el lado vacío de la mesa (el sitio del espectador).
- **9:16 (TikTok):** la herramienta recompone el vertical (`estudio.json` → `vertical: regenerar`). El estilo lo
  facilita: lo esencial (llama, rostro, objeto) cabe en el **tercio central** de cada 16:9 y la oscuridad lateral
  se puede quitar sin perder nada. Equivalente nativo: el eje de profundidad del escenógrafo (mirar a lo largo
  de la mesa hacia el futuro).
- **Zonas seguras para móvil:** nada esencial en el 20 % inferior (subtítulos e interfaz de TikTok) ni pegado al
  borde derecho del vertical (iconos). Rostros de primer plano: al menos un tercio de la altura del cuadro vertical.
- **Contraste en móvil:** negros profundos pero con detalle (no aplastados), para que la imagen no se vuelva una
  mancha negra con el brillo bajo de un teléfono. El sujeto siempre es la zona más clara o la de más contraste.
- **Objetos legados** (R13): siempre con contorno reconocible y un filo de luz lateral de la llama; en la penumbra
  izquierda se leen por silueta.
- **Lentes de referencia:** 35-50 mm para la mesa, 85 mm o más para primeros planos (con la llama desenfocada en
  primer término), 24 mm para los mundos de época. Sin planos aberrantes ni inclinados; contrapicados sólo para
  la grandeza de un mundo (estela, zigurat, telares).

### Lo que SÍ
- Figuras realistas, rostros concretos y vivos, materiales históricos sobrios.
- Una sola luz dominante y motivada; sombras reales; mucho espacio negativo.
- Mundos de época con su propia luz, pero siempre detrás y más brumosos que la mesa.
- Insertos de época sin mesa: luz natural del lugar, preferiblemente rasante (amanecer, atardecer, rayos por
  ventanas); el mediodía se admite si hay sombras profundas.

### Lo que NO
- Texto, letras, números, inscripciones legibles (jeroglíficos, cuneiforme, caracteres chinos, alfabetos),
  logotipos, firmas, marcas de agua, interfaz.
- Personas que parezcan estatuas, relieves o bustos de mármol.
- Aureolas, brillos mágicos, chispas, efectos de fantasía o de ciencia ficción, destellos de lente.
- Aspecto de dibujo animado, anime, render 3D o plástico; piel de anuncio; HDR saturado.
- Blancos anaranjados; pieles aclaradas u oscurecidas; clichés exotizantes (humo místico, «Oriente» genérico).
- Objetos u arquitectura fuera de época (salvo la mesa misma, R14).

### Tres referencias artísticas (en palabras; nunca como instrucción de copia en los prompts)
1. **La pintura tenebrista barroca a la luz de una vela** (siglo XVII): figuras que emergen de un fondo negro,
   iluminadas por una sola llama pequeña, con una calma casi religiosa y sin efectismo.
2. **El cine histórico rodado con luz de velas real**: escenas de interiores de época iluminadas sólo por velas con
   objetivos muy luminosos, rostros suaves y cálidos, fondos que se hunden en la penumbra y una composición
   de cuadro fijo.
3. **La pintura de paisaje atmosférica del siglo XIX unida a la lámina de reconstrucción arqueológica**: para los
   mundos de época, la profundidad, la bruma y la luz que atraviesa el aire, con el rigor de materiales y
   arquitectura de una ilustración de museo.

### Cómo revisar las referencias cuando se generen (lista para la fase 1b)
- Cuadro de estilo: la llama es el punto más brillante; la silla vacía se lee en miniatura; los extremos de la
  mesa se pierden; no hay texto; el recorte central (un tercio) funciona como vertical.
- Hojas de personaje: luz neutra; blancos y cremas distinguibles **entre** hojas (comparar Ptahhotep, Zaratustra,
  Pitágoras, Enheduanna, Maitreyi y Uddalaka lado a lado); nadie parece estatua.
- Placas: mesa_eterna primero (con su anillo de oscuridad); los mundos, con su luz propia y sin texto.
- Prueba de blancos recomendada antes del primer storyboard: un plano de Ptahhotep y uno de Pitágoras sentados
  ante la llama; si el blanco se vuelve naranja, se corrige `iluminacion` antes de producir.

---

## 2. Alternativa A: «Fotorrealismo de cine histórico»

**En una frase:** fotogramas que parecen sacados de una película o un docudrama de gran presupuesto, rodados en
35 mm con luz práctica real.

**Cambio en `estilo.json`** (`paleta`, `iluminacion`, `prohibido` y `escena_muestra` se mantienen; se sustituyen
`prompt_base` y `textura`):

- `prompt_base`:
  `Photorealistic cinematic film still from a prestige historical docudrama, shot on 35mm film with a large-format cinema camera and fast prime lenses. Real people with natural skin texture and specific, believable faces; real fabrics, clay, stone, wood and metal; practical motivated light with deep, rich blacks that keep their detail; restrained naturalistic colour grade; natural shallow depth of field; subtle organic film grain. A single clear focal subject with a strong silhouette readable at phone-thumbnail size, generous negative space. Mood: solemn, quiet, intimate; never fantasy, never glamour.`
- `textura`:
  `Organic 35mm film grain and gentle halation around the flame; true-to-life material detail (linen weave, wool fibres, clay, worn stone, old wood, bronze); no painterly strokes, no plastic CGI sheen.`

**Pros:** máximo impacto «de cine» y de documental contemporáneo; muy competitivo en YouTube; las texturas de
época (lino, barro, piedra) lucen mucho.
**Contras:** mayor riesgo de rostros inestables entre planos y episodios (190 episodios con decenas de planos);
los errores del generador (manos, ojos, objetos) se notan más; puede parecer «foto de lo que pasó» y chocar con
R15 (no sabemos cómo eran); las épocas tienden a parecer recreaciones de vestuario; más rechazos y regeneraciones
(coste y tiempo).

---

## 3. Alternativa B: «Novela gráfica de tinta y gouache»

**En una frase:** ilustración editorial adulta: línea de tinta segura, grandes masas de negro sólido y color
plano de gouache, como una novela gráfica histórica.

**Cambio en `estilo.json`** (se sustituyen `prompt_base` y `textura`; en `prohibido` conviene quitar
«cartoon» y dejar «childish cartoon proportions»; el resto se mantiene):

- `prompt_base`:
  `Hand-made editorial illustration in ink and gouache, like a sober historical graphic novel for adults: confident black ink linework, large areas of solid black, flat layered gouache colour with a limited palette per scene, naturalistic proportions and specific faces, cinematic framing with a single clear focal subject and bold simple silhouettes readable at phone-thumbnail size. The single warm light is painted as clean graphic shapes of colour against the black. Mood: solemn, quiet, timeless; not cartoonish, no exaggerated proportions.`
- `textura`:
  `Visible ink line with slight brush variation, flat matte gouache with soft dry-brush edges, subtle off-white paper grain; no gradients that look digital, no 3D shading.`

**Pros:** la más legible en móvil y la más fácil de mantener coherente (las formas planas se repiten mejor);
identidad de marca muy reconocible en miniaturas y redes; regenerar sale más barato porque los errores pesan menos.
**Contras:** se aleja de lo «cinematográfico» que pide el género; menos solemne y menos inmersiva en los mundos
de época; el detalle de materiales (lino frente a lana) y la luz de la llama pierden riqueza, de modo que el
problema de los blancos se resuelve sólo por silueta y color plano; riesgo de parecer contenido infantil o
educativo escolar.

---

## 4. Recomendación
**El estilo principal (Claroscuro de la llama).** Es el que mejor une las tres exigencias del concepto
—documental, histórico y **cinematográfico**— con la realidad de producir 190 episodios con imágenes
generadas: unidad entre épocas, honestidad sobre lo que no sabemos (R15), máxima legibilidad en el móvil y la
llama como firma del estilo. La alternativa A es la opción si el productor prioriza el impacto realista por encima
de la coherencia a largo plazo; la B, si prioriza la marca en redes y la economía de producción.

## 5. Ajustes hechos en fichas para encajar en el estilo (sin cambiar identidad)
Sólo redacción visual; ningún `rasgo_inmutable` ni `elemento_fijo` cambiado. Detalle en la bitácora (2026-12-01).
- **Referencias a estatuas y relieves quitadas del texto que lee el generador** (Ipuur, Hammurabi, Hesíodo,
  Pitágoras, Enheduanna): con un estilo pintado, «tipo busto capitolino» o «como en el relieve de la estela»
  empuja al generador a pintar piedra en lugar de piel. La fuente iconográfica sigue documentada en cada ficha
  de `personajes/*.md`.
- **Blancos y cremas diferenciados por material** (Ptahhotep, Pitágoras, Zaratustra, Enheduanna, Maitreyi, Uddalaka).
- **Siluetas oscuras que no se pierden en el negro:** índigo de Hammurabi «claramente azul, nunca negro»; seda negra
  de Guan Zhong con brillo; borde de la capa de piel de cabra de Hesíodo que recoge la luz.
- **mesa_eterna (`iluminacion`):** llama «dorada, nunca naranja»; relleno frío muy tenue y filo frío; rostros
  iluminados de abajo pero suavizados (sin luz de película de terror); blancos que siguen blancos.
- **fabrica_textil_industrial (`iluminacion`):** «plana» → rayos suaves en la bruma y sombra entre telares.
- **metropoli_red_digital:** se confirman los hilos de luz simbólicos, finos y tenues, nunca neón.
