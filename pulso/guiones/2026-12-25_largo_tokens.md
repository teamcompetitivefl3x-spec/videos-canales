# VIDEO — La IA no sabe cuántas R tiene «strawberry»… y no es por lo que te contaron

Formato: explicador / curiosidad · Español neutro · Narración en off
Duración objetivo: 9:00–10:00

---

## 1. GANCHO

Hazle esta pregunta a una inteligencia artificial: ¿cuántas erres tiene la palabra strawberry, fresa en inglés? Son tres. Durante meses, algunos de los modelos más avanzados del mundo respondieron con total seguridad: dos. Una IA capaz de escribir código y aprobar exámenes de medicina tropezaba con una pregunta de primer grado. Y la explicación que todos repitieron tiene un detalle que casi nadie cuenta.

Hoy vas a ver qué ve de verdad una IA cuando le escribes, por qué una palabra rarísima la volvía loca, por qué escribirle en español le cuesta más trabajo que en inglés, y qué descubrieron unos investigadores de Madrid que cambia la historia.

## 2. LA PREGUNTA

Empecemos por el meme. A mediados de dos mil veinticuatro, la pregunta de la fresa se volvió un clásico en internet. La gente la usaba para burlarse de la IA. En agosto de ese año, la revista TechCrunch publicó un artículo con un título directo: por qué la IA no sabe deletrear strawberry. Según el artículo, modelos como GPT-4o y Claude respondían que la letra aparecía dos veces.

Y la historia tuvo un giro casi poético. En julio de dos mil veinticuatro, la agencia Reuters reveló que OpenAI trabajaba en secreto en un proyecto de razonamiento con un nombre en clave. ¿Sabes cuál era? Strawberry. Fresa. Ese proyecto se presentó el doce de septiembre con el nombre o1, el primer modelo de OpenAI que se toma un tiempo para pensar antes de responder.

Pero la pregunta de fondo sigue en pie. ¿Cómo puede algo tan inteligente fallar en algo tan simple? Para entenderlo, hay que mirar el texto como lo mira una máquina.

## 3. LO QUE VE LA IA

Cuando tú escribes, ves letras. La IA no. Antes de llegar al modelo, tu texto pasa por una pieza que se llama tokenizador. Su trabajo es cortar el texto en pedazos, llamados tokens, y convertir cada pedazo en un número.

Un token puede ser una palabra entera, un trozo de palabra o un signo. Lo hicimos con los tokenizadores públicos que usa OpenAI. La palabra strawberry, con un espacio delante, como aparece en medio de una frase, es un solo token. Uno. Para el modelo, esa palabra entera es un número, sin letras adentro.

Y si la escribes sola, sin el espacio, se parte en tres pedazos: s t, r a w y berry. Ninguno de esos pedazos es una letra suelta. La IA nunca ve la erre: ve fichas que contienen erres, pero no puede mirar adentro de la ficha.

Por eso un investigador de la Universidad de Alberta lo explicó así en ese artículo: cuando el modelo ve la palabra the, tiene una representación de lo que significa, pero no sabe nada de la te, la hache y la e.

¿Y de dónde salen esos pedazos? De un truco viejísimo. En mil novecientos noventa y cuatro, un programador llamado Philip Gage publicó un método para comprimir archivos. La idea era simple: buscar el par de símbolos que más se repite y reemplazarlo por uno nuevo. Y repetir. Y repetir.

En dos mil quince, investigadores de la Universidad de Edimburgo adaptaron ese método para traducir palabras raras con inteligencia artificial. Y de ahí pasó a los grandes modelos de lenguaje. Se llama codificación por pares de bytes.

Funciona así: el sistema lee montañas de texto y va pegando los pedazos más frecuentes. La te con la hache. Esos dos con la e. Al final, las palabras más comunes quedan enteras y las raras se arman con piezas.

El vocabulario de GPT-2 tenía unas cincuenta mil piezas. El de GPT-4, unas cien mil. El de GPT-4o, unas doscientas mil. Es como un Lego: el modelo no ve el castillo ladrillo por ladrillo, ve bloques ya armados.

## 4. LA PALABRA FANTASMA

Y ese Lego tiene piezas raras. Muy raras.

En febrero de dos mil veintitrés, dos investigadores, Jessica Rumbelow y Matthew Watkins, revisaban las piezas del vocabulario de GPT-3 y encontraron algo inquietante. Había tokens que el modelo parecía no poder ni pronunciar.

El más famoso era una palabra sin sentido: SolidGoldMagikarp. Comprobamos que, en el tokenizador de esa época, ocupa un solo token. Cuando le pedían al modelo que repitiera esa palabra, no podía. En una prueba respondió con otra palabra: distribute. Con otros tokens parecidos, las respuestas eran todavía más locas. A uno le contestó: eres una banana. A otro: eres un idiota.

¿Qué estaba pasando? Su hipótesis fue esta: el tokenizador se armó con texto sacado de internet, incluidos hilos de Reddit y restos de páginas web. Pero el modelo se entrenó con un texto más filtrado. Así que esas piezas existían en su vocabulario… pero casi nunca las había visto en uso. Eran como palabras de un diccionario que nadie le enseñó a leer.

Pocos días después, ChatGPT ya no caía con esa palabra. Hoy, en los tokenizadores más nuevos, SolidGoldMagikarp se parte en cinco pedazos normales. El fantasma desapareció.

## 5. EL IMPUESTO DEL ESPAÑOL

Ahora viene la parte que te toca a ti, porque estás viendo esto en español.

Hicimos una prueba sencilla. La frase en inglés: the cat is sleeping on the sofa because it is tired. Doce tokens. La misma frase en español: el gato está durmiendo en el sofá porque está cansado. Con el tokenizador de GPT-2, veinte tokens. Con el de GPT-4, dieciséis. Con el de GPT-4o, catorce.

Y fíjate en esto: strawberry, en medio de una frase, es un solo token. Fresa, en el mismo lugar, son dos: una efe suelta y resa.

Probamos con algo más serio: el primer artículo de la Declaración Universal de Derechos Humanos, en sus versiones oficiales. En inglés ocupa treinta y tres tokens. En español, con el tokenizador de GPT-2, cincuenta y ocho. Con el de GPT-4, cuarenta y cuatro. Con el de GPT-4o, treinta y ocho. Mejoró muchísimo, pero el español todavía necesita un quince por ciento más de piezas para decir lo mismo.

¿Y por qué importa? Porque las empresas de IA cobran por token. Y porque la memoria del modelo, su ventana de contexto, también se mide en tokens.

En dos mil veintitrés, un equipo de la Universidad de Oxford midió esto en diecisiete tokenizadores. Encontró diferencias de hasta quince veces entre idiomas para decir lo mismo. Y señaló tres consecuencias: más costo, respuestas más lentas y menos espacio para el contexto. Para el español, la diferencia es chica. Para idiomas con menos texto en internet, es enorme.

## 6. EL GIRO

Entonces, caso cerrado: la IA no cuenta letras porque no ve letras. ¿Verdad? Bueno… no del todo.

En diciembre de dos mil veinticuatro, investigadores de la Universidad Politécnica de Madrid, junto a un colega de una universidad china, decidieron poner esa explicación a prueba. Tomaron diez mil palabras al azar y le pidieron a ocho modelos, entre ellos GPT-4o y varios de Llama, que contaran sus letras.

Si el problema fueran los tokens, las palabras partidas en más pedazos deberían fallar más. Y no fue así. La relación entre errores y cantidad de tokens fue débil. En GPT-4o, apenas cero coma diecinueve en una escala que llega a uno.

Lo que sí predecía los errores era otra cosa: las letras repetidas. Cuantas más veces se repetía una letra dentro de la palabra, más se equivocaba el modelo. En GPT-4o, esa relación fue de cero coma cincuenta. En uno de los modelos de Llama, de cero coma setenta y dos.

Y strawberry es justo eso: una palabra con la erre repetida tres veces, dos de ellas juntas. Su conclusión: el problema no es tanto que no vea las letras, sino que contar, para estos modelos, es una operación difícil.

O sea: la explicación de los tokens es real, pero incompleta. Es como culpar a los anteojos cuando el problema también está en la cuenta.

## 7. ¿UN MUNDO SIN TOKENS?

¿Y se puede eliminar el tokenizador? Algunos lo están intentando.

En diciembre de dos mil veinticuatro, Meta presentó una arquitectura llamada Byte Latent Transformer. En lugar de un vocabulario fijo, lee el texto byte por byte y lo agrupa en parches de tamaño variable: más cortos donde el texto es difícil, más largos donde es predecible. Según Meta, igualó el rendimiento de los modelos con tokens, con mejoras en eficiencia y robustez, en pruebas de hasta ocho mil millones de parámetros.

Y la carrera sigue. En noviembre de este año, un equipo de la India publicó un tokenizador para doscientos cuatro idiomas que puede juntar varias palabras en una sola pieza. Según el estudio, con un vocabulario del mismo tamaño que el de GPT-4o, necesita un seis por ciento menos de tokens en inglés, y menos que GPT-4o en ciento sesenta y uno de los doscientos cuatro idiomas. Eso sí: por ahora solo midieron compresión. Todavía no entrenaron un modelo con él.

## 8. QUÉ HACER CON ESTO

Bajemos todo esto a tierra con tres consejos.

Uno: si necesitas contar letras, sílabas o caracteres, no confíes en la respuesta directa. Pídele que separe la palabra letra por letra antes de contar, o que lo resuelva con código. Los modelos que razonan antes de responder fallan mucho menos, pero igual verifica.

Dos: cuidado con los límites de caracteres. Si le pides un título de sesenta caracteres o un tuit justo, cuenta tú. El modelo no mide en letras: mide en pedazos.

Y tres: si usas la IA por su API, donde se paga por token, escribir en español puede costar un poco más. No es para dejar de usarla en tu idioma: es para escribir instrucciones claras y sin relleno.

## 9. CIERRE

Repasemos. La IA no lee letras: lee fichas. Esas fichas vienen de un truco de compresión de mil novecientos noventa y cuatro, a veces esconden fantasmas y hacen que el español ocupe más espacio. Pero el error de la fresa no es solo culpa de las fichas: contar, para estas máquinas, sigue siendo difícil.

La próxima vez que una IA te sorprenda con algo brillante y después tropiece con algo obvio, acuérdate de esto: no piensa como tú, ni siquiera lee como tú.

Haz la prueba y cuéntame en los comentarios: ¿cuántas erres te dijo que tiene ferrocarril?

Y si te gustan los videos que explican la IA con datos y sin humo, suscríbete a Pulso IA. Nos vemos en el próximo.
