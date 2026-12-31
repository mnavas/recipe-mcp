// i18n.js — the Cookbook in Spanish and Japanese.
//
// app.js writes its interface in English. This file translates the page as it is
// drawn, so app.js stays as it ships and updates from upstream keep merging cleanly.
// Recipes themselves (names, ingredients, steps, notes, tags) are never translated:
// they're yours, in whatever language you wrote them.
//
// Settings → Language picks the language (saved in this browser), with an option to
// translate the measurement units too (cups → tazas / カップ).
(function () {
  "use strict";
  const LANGS = [["en", "English"], ["es", "Español"], ["ja", "日本語"]];
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch { return d; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch { /* full */ } };
  // ?lang=es (and &units=0) in the address also sets it, e.g. on a phone link
  const q = new URLSearchParams(location.search);
  if (LANGS.some(([k]) => k === q.get("lang"))) set("cb-lang", q.get("lang"));
  if (q.has("units")) set("cb-lang-units", q.get("units") === "0" ? "0" : "1");
  // ?i18n-debug: collect the English left on the page (window.cookbookI18n.missing), to
  // find texts a new version of app.js added
  const DEBUG = q.has("i18n-debug");
  const missing = new Set(), made = new Set();
  const LANG = LANGS.some(([k]) => k === get("cb-lang", "en")) ? get("cb-lang", "en") : "en";
  const UNITS_ON = get("cb-lang-units", "1") === "1";
  const L = LANG === "es" ? 0 : LANG === "ja" ? 1 : -1;
  document.documentElement.lang = LANG;

  /* ------------------------------------------------------------ phrases
     [English, Español, 日本語] — English exactly as app.js shows it. */
  const PHRASES = [
    // home, list, navigation
    ["Recipes", "Recetas", "レシピ"],
    ["All recipes", "Todas las recetas", "すべてのレシピ"],
    ["My recipes", "Mis recetas", "マイレシピ"],
    ["All", "Todas", "すべて"],
    ["Fewer", "Menos", "少なく表示"],
    ["Search recipes", "Buscar recetas", "レシピを検索"],
    ["Search your recipes", "Busca en tus recetas", "レシピを検索"],
    ["Settings", "Configuración", "設定"],
    ["New recipe", "Nueva receta", "新しいレシピ"],
    ["New recipe (N)", "Nueva receta (N)", "新しいレシピ (N)"],
    ["New", "Nueva", "新規"],
    ["Import", "Importar", "インポート"],
    ["Import a recipe", "Importar una receta", "レシピをインポート"],
    ["Import a recipe or a cookbook file (I)", "Importar una receta o un archivo de recetario (I)", "レシピまたはクックブックファイルをインポート (I)"],
    ["Import a cookbook file…", "Importar un archivo de recetario…", "クックブックファイルをインポート…"],
    ["Open on your phone", "Abrir en tu celular", "スマートフォンで開く"],
    ["Keyboard shortcuts", "Atajos de teclado", "キーボードショートカット"],
    ["Good morning", "Buenos días", "おはようございます"],
    ["Good afternoon", "Buenas tardes", "こんにちは"],
    ["Good evening", "Buenas noches", "こんばんは"],
    ["Late-night cooking", "Cocina de medianoche", "深夜のお料理"],
    ["What are we", "¿Qué vamos a", "今日は何を"],
    ["cooking", "cocinar", "作り"],
    ["today?", "hoy?", "ましょう？"],
    ["What's cooking?", "¿Qué se cocina?", "何を作りますか？"],
    ["Recently changed", "Cambiadas hace poco", "最近の変更"],
    ["Cooking now", "Cocinando ahora", "調理中"],
    ["Browse by group", "Ver por grupo", "グループ別に見る"],
    ["Show every group", "Mostrar todos los grupos", "すべてのグループを表示"],
    ["Show all recipes", "Mostrar todas las recetas", "すべてのレシピを表示"],
    ["Matching recipes", "Recetas que coinciden", "一致するレシピ"],
    ["Nothing matches.", "Nada coincide.", "一致するものはありません。"],
    ["Nothing matches. Try another word.", "Nada coincide. Prueba con otra palabra.", "一致するものはありません。別の言葉で試してください。"],
    ["No recipes yet.", "Todavía no hay recetas.", "まだレシピがありません。"],
    ["Your cookbook is empty", "Tu recetario está vacío", "クックブックは空です"],
    ["Your whole cookbook", "Todo tu recetario", "クックブック全体"],
    ["Back to the cookbook", "Volver al recetario", "クックブックに戻る"],
    ["Can't open the cookbook", "No se puede abrir el recetario", "クックブックを開けません"],
    ["Can't reach the Cookbook — is it still running on the computer?", "No se puede conectar con Cookbook — ¿sigue abierto en la computadora?", "Cookbook に接続できません。コンピューターでまだ動いていますか？"],
    ["Lost the connection to the Cookbook.", "Se perdió la conexión con Cookbook.", "Cookbook との接続が切れました。"],
    ["Load the new version", "Cargar la versión nueva", "新しいバージョンを読み込む"],
    ["Retry", "Reintentar", "再試行"],
    ["just now", "justo ahora", "たった今"],
    ["yesterday", "ayer", "昨日"],
    ["Start a book", "Empezar un libro", "本を作り始める"],
    ["Go to your book", "Ir a tu libro", "本へ移動"],
    ["Open it", "Abrirla", "開く"],
    ["Open", "Abrir", "開く"],
    ["Close", "Cerrar", "閉じる"],
    ["Back", "Atrás", "戻る"],
    ["More", "Más", "その他"],
    ["Cancel", "Cancelar", "キャンセル"],
    ["Done", "Listo", "完了"],
    ["Undo", "Deshacer", "元に戻す"],
    ["Undone", "Deshecho", "元に戻しました"],
    ["Clear", "Borrar", "クリア"],
    ["clear", "borrar", "クリア"],
    ["Add", "Agregar", "追加"],
    ["Added", "Agregado", "追加しました"],
    ["Remove", "Quitar", "削除"],
    ["Deleted", "Eliminado", "削除しました"],
    ["Discard", "Descartar", "破棄"],
    ["Skip", "Omitir", "スキップ"],
    ["Got it", "Entendido", "了解"],
    ["or", "o", "または"],
    ["of", "de", "/"],
    ["optional", "opcional", "任意"],
    ["Notification", "Notificación", "通知"],

    // recipe page
    ["Ingredients", "Ingredientes", "材料"],
    ["Ingredient", "Ingrediente", "材料"],
    ["ingredient", "ingrediente", "材料"],
    ["step", "paso", "手順"],
    ["section", "sección", "セクション"],
    ["Method", "Preparación", "作り方"],
    ["Step", "Paso", "手順"],
    ["Notes", "Notas", "メモ"],
    ["Makes", "Rinde", "分量"],
    ["Make", "Preparar", "作る量"],
    ["Recipe", "Receta", "レシピ"],
    ["Photos", "Fotos", "写真"],
    ["Updated", "Actualizada", "更新"],
    ["tap to tick off", "toca para marcar", "タップしてチェック"],
    ["Grams and millilitres", "Gramos y mililitros", "グラムとミリリットル"],
    ["US cups and spoons", "Tazas y cucharas de EE. UU.", "米国式のカップとスプーン"],
    ["Grams, with cups in brackets — 500 g (4 cups)", "Gramos, con tazas entre paréntesis — 500 g (4 tazas)", "グラム、カッコ内にカップ — 500 g（4カップ）"],
    ["Cups, with grams in brackets — 4 cups (500 g)", "Tazas, con gramos entre paréntesis — 4 tazas (500 g)", "カップ、カッコ内にグラム — 4カップ（500 g）"],
    ["publisher's guidelines set", "pautas de la editorial definidas", "出版社のガイドライン設定済み"],
    ["bread, quick, vegetarian…", "pan, rápido, vegetariano…", "パン、時短、ベジタリアン…"],
    ["Prep", "Preparación", "下ごしらえ"],
    ["Ready in", "Listo en", "所要時間"],
    ["Hands-on time", "Tiempo de trabajo activo", "実働時間"],
    ["try “45 min”, “1 h 30” or “20-30 min”", "prueba “45 min”, “1 h 30” o “20-30 min”", "「45 min」「1 h 30」「20-30 min」のように"],
    ["Hands-on time: measuring, chopping, kneading", "Tiempo de trabajo activo: medir, picar, amasar", "実働時間：計量、カット、こねる"],
    ["From starting to eating, waiting included", "Desde que empiezas hasta comer, esperas incluidas", "作り始めてから食べるまで（待ち時間を含む）"],
    ["From starting to eating, waiting included: rising, resting, baking", "Desde que empiezas hasta comer, esperas incluidas: levar, reposar, hornear", "作り始めてから食べるまで（発酵・休ませ・焼成を含む）"],
    ["Amounts", "Cantidades", "分量"],
    ["Amount", "Cantidad", "分量"],
    ["Unit", "Unidad", "単位"],
    ["unit", "unidad", "単位"],
    ["As written", "Como está escrita", "原文のまま"],
    ["as written", "como está escrita", "原文のまま"],
    ["As printed", "Como se imprimirá", "印刷時の表示"],
    ["As it will be printed, in the book's house style", "Como se imprimirá, con el estilo del libro", "本のハウススタイルで印刷される通りに"],
    ["Metric", "Métrico", "メートル法"],
    ["US", "EE. UU.", "米国式"],
    ["Baker's %", "% panadero", "ベーカーズ％"],
    ["Start cooking", "Empezar a cocinar", "調理を始める"],
    ["Continue", "Continuar", "続ける"],
    ["Edit", "Editar", "編集"],
    ["Edit this recipe", "Editar esta receta", "このレシピを編集"],
    ["Edit it", "Editarla", "編集する"],
    ["Ask Claude", "Preguntar a Claude", "Claude に聞く"],
    ["Ask Claude (A)", "Preguntar a Claude (A)", "Claude に聞く (A)"],
    ["Ask Claude (open / close)", "Preguntar a Claude (abrir / cerrar)", "Claude に聞く（開く／閉じる）"],
    ["Print or share this recipe", "Imprimir o compartir esta receta", "このレシピを印刷・共有"],
    ["Print, export or share recipes", "Imprimir, exportar o compartir recetas", "レシピを印刷・書き出し・共有"],
    ["Print, export or share recipes…", "Imprimir, exportar o compartir recetas…", "レシピを印刷・書き出し・共有…"],
    ["Copy the list as text, to paste into a message", "Copiar la lista como texto, para pegarla en un mensaje", "リストをテキストとしてコピー（メッセージに貼り付け用）"],
    ["Ingredients copied — paste them into a message", "Ingredientes copiados — pégalos en un mensaje", "材料をコピーしました。メッセージに貼り付けてください"],
    ["Couldn't copy here — select the list and copy it by hand", "No se pudo copiar aquí — selecciona la lista y cópiala a mano", "ここではコピーできません。リストを選択して手動でコピーしてください"],
    ["Duplicate", "Duplicar", "複製"],
    ["Delete recipe", "Eliminar receta", "レシピを削除"],
    ["Download as JSON", "Descargar como JSON", "JSON でダウンロード"],
    ["Add to a book", "Agregar a un libro", "本に追加"],
    ["Add to a book…", "Agregar a un libro…", "本に追加…"],
    ["Added to the book", "Agregada al libro", "本に追加しました"],
    ["It's already in that book", "Ya está en ese libro", "すでにその本に入っています"],
    ["New book…", "Libro nuevo…", "新しい本…"],
    ["This recipe isn't here any more", "Esta receta ya no está aquí", "このレシピはもうありません"],
    ["It may have been deleted or renamed.", "Puede que se haya eliminado o cambiado de nombre.", "削除されたか、名前が変更された可能性があります。"],
    ["Weigh it or measure it by volume", "Pesarlo o medirlo por volumen", "重さで量るか、容量で量るか"],
    ["Weigh it", "Pesarlo", "重さで量る"],
    ["Measure it", "Medirlo", "容量で量る"],
    ["Automatic", "Automático", "自動"],
    ["on the scale", "en la balanza", "はかりで"],
    ["cups, spoons, ml", "tazas, cucharas, ml", "カップ、スプーン、ml"],
    ["by count", "por unidades", "個数で"],
    ["liquids and spoonfuls by volume, the rest by weight", "líquidos y cucharadas por volumen, lo demás por peso", "液体とスプーン量は容量で、その他は重さで"],
    ["No volume for this one: the app doesn't know how dense it is.", "Sin volumen para este: la app no conoce su densidad.", "この材料は容量で表示できません。密度が分からないためです。"],
    ["No weight for this one.", "Sin peso para este.", "この材料は重さで表示できません。"],
    ["Saved with this recipe: cook mode, prints and Claude use it too.", "Se guarda con esta receta: el modo cocina, la impresión y Claude también lo usan.", "このレシピに保存されます。調理モード、印刷、Claude でも使われます。"],
    ["Oven temperatures", "Temperaturas del horno", "オーブンの温度"],
    ["Water boils at about", "El agua hierve a unos", "水の沸点は約"],
    ["— boiling and simmering take a little longer.", "— hervir y cocer a fuego lento toma un poco más.", "— 茹でる・煮込むのに少し時間がかかります。"],
    ["g total", "g en total", "g（合計）"],
    ["Source:", "Fuente:", "出典："],
    ["Photo", "Foto", "写真"],
    ["Add photos", "Agregar fotos", "写真を追加"],
    ["Add a photo of the dish", "Agregar una foto del plato", "料理の写真を追加"],
    ["Adding the photo…", "Agregando la foto…", "写真を追加しています…"],
    ["Photo added", "Foto agregada", "写真を追加しました"],
    ["Photo removed", "Foto quitada", "写真を削除しました"],
    ["Cover photo", "Foto de portada", "表紙の写真"],
    ["Make it the cover", "Usarla de portada", "表紙にする"],
    ["This is now the cover photo", "Ahora es la foto de portada", "表紙の写真になりました"],
    ["The dish", "El plato", "料理"],
    ["Goes with", "Va con", "対応"],
    ["Caption · optional", "Pie de foto · opcional", "キャプション（任意）"],
    ["Next photo", "Foto siguiente", "次の写真"],
    ["Previous photo", "Foto anterior", "前の写真"],
    ["or drop images on the page", "o suelta imágenes en la página", "またはページに画像をドロップ"],
    ["click one for its caption, or to move it to a step", "haz clic en una para su pie de foto, o para moverla a un paso", "クリックしてキャプションを付けるか、手順に移動"],
    ["Choose image files (JPEG, PNG or WebP)", "Elige archivos de imagen (JPEG, PNG o WebP)", "画像ファイルを選んでください（JPEG、PNG、WebP）"],
    ["That step's photos now go with the dish", "Las fotos de ese paso ahora van con el plato", "その手順の写真は料理の写真になりました"],
    ["Couldn't add it", "No se pudo agregar", "追加できませんでした"],

    // editing
    ["Recipe name", "Nombre de la receta", "レシピ名"],
    ["The recipe's name", "El nombre de la receta", "レシピの名前"],
    ["Give the recipe a name first", "Primero ponle un nombre a la receta", "まずレシピに名前を付けてください"],
    ["Save recipe", "Guardar receta", "レシピを保存"],
    ["All changes saved", "Todos los cambios guardados", "すべての変更を保存しました"],
    ["Saving…", "Guardando…", "保存しています…"],
    ["Not saved yet", "Aún no se ha guardado", "まだ保存されていません"],
    ["Couldn't save", "No se pudo guardar", "保存できませんでした"],
    ["Couldn't save ·", "No se pudo guardar ·", "保存できませんでした ·"],
    ["Save now (editing)", "Guardar ahora (al editar)", "今すぐ保存（編集中）"],
    ["Editing…", "Editando…", "編集中…"],
    ["Editing", "Editando", "編集中"],
    ["Delete this recipe", "Eliminar esta receta", "このレシピを削除"],
    ["Add ingredient", "Agregar ingrediente", "材料を追加"],
    ["Add step", "Agregar paso", "手順を追加"],
    ["Add section", "Agregar sección", "セクションを追加"],
    ["Section name", "Nombre de la sección", "セクション名"],
    ["Remove the heading (its rows stay)", "Quitar el título (sus filas se quedan)", "見出しを削除（行は残ります）"],
    ["Dough", "Masa", "生地"],
    ["Filling", "Relleno", "フィリング"],
    ["Dough, Filling, Sauce", "Masa, Relleno, Salsa", "生地、フィリング、ソース"],
    ["Make the dough", "Hacer la masa", "生地を作る"],
    ["For recipes in parts: “Dough” and “Filling”, “Sauce” and “Meat”", "Para recetas en partes: “Masa” y “Relleno”, “Salsa” y “Carne”", "パートに分かれたレシピに：「生地」と「フィリング」、「ソース」と「肉」"],
    ["For methods in parts: make the dough, make the filling, assemble", "Para preparaciones en partes: hacer la masa, hacer el relleno, armar", "パートに分かれた作り方に：生地を作る、フィリングを作る、組み立てる"],
    ["Amount, unit, name · missed one? use the + between rows · paste a whole list into a name box", "Cantidad, unidad, nombre · ¿te faltó uno? usa el + entre filas · pega una lista entera en una casilla de nombre", "分量・単位・名前 · 抜けたら行の間の＋で追加 · 名前の欄にリストをまるごと貼り付けられます"],
    ["One step per box · the + between steps adds one there · write times as numbers (“rest 30 min”) to get timers", "Un paso por casilla · el + entre pasos agrega uno ahí · escribe los tiempos con números (“reposar 30 min”) para tener temporizadores", "1つの欄に1手順 · 手順の間の＋で追加 · 時間を数字で書くとタイマーになります（「30 min 休ませる」）"],
    ["Tags", "Etiquetas", "タグ"],
    ["Source", "Fuente", "出典"],
    ["A link, a book, Grandma…", "Un enlace, un libro, la abuela…", "リンク、本、おばあちゃん…"],
    ["Tips, what worked, what to try next time", "Consejos, qué funcionó, qué probar la próxima vez", "コツ、うまくいったこと、次に試すこと"],
    ["serving", "porción", "人分"],
    ["servings", "porciones", "人分"],
    ["How many", "Cuántos", "数"],
    ["Changed", "Cambiado", "変更あり"],
    ["This recipe was changed somewhere else (maybe by Claude) while you were editing.", "Esta receta se cambió en otro lugar (quizás Claude) mientras la editabas.", "編集中に別の場所で（Claude かもしれません）このレシピが変更されました。"],
    ["Keep mine", "Conservar la mía", "自分の方を残す"],
    ["Replace mine", "Reemplazar la mía", "自分の方を置き換える"],
    ["Keep both", "Conservar ambas", "両方残す"],
    ["you already have one with this name", "ya tienes una con este nombre", "同じ名前のレシピがすでにあります"],
    ["Here's the recipe — check it, then press Save recipe", "Aquí está la receta — revísala y luego pulsa Guardar receta", "レシピができました。確認してから「レシピを保存」を押してください"],
    ["Imported — check it, then save", "Importada — revísala y luego guárdala", "インポートしました。確認してから保存してください"],
    ["Click to change", "Haz clic para cambiar", "クリックして変更"],
    ["Drag to reorder", "Arrastra para reordenar", "ドラッグして並べ替え"],
    ["Original", "Original", "元の状態"],

    // cook mode, timers
    ["Finish cooking", "Terminar de cocinar", "調理を終える"],
    ["Done · next", "Listo · siguiente", "完了 · 次へ"],
    ["All steps", "Todos los pasos", "すべての手順"],
    ["All steps done", "Todos los pasos listos", "すべての手順が完了"],
    ["Last step done", "Último paso listo", "最後の手順が完了"],
    ["No steps yet.", "Todavía no hay pasos.", "まだ手順がありません。"],
    ["Nicely done!", "¡Bien hecho!", "お疲れさまでした！"],
    ["Nicely done — your note is on the recipe", "Bien hecho — tu nota quedó en la receta", "お疲れさまでした。メモをレシピに追加しました"],
    ["Enjoy!", "¡Buen provecho!", "召し上がれ！"],
    ["Add the note to the recipe", "Agregar la nota a la receta", "メモをレシピに追加"],
    ["Needed 5 more minutes; less salt next time…", "Necesitó 5 minutos más; menos sal la próxima vez…", "あと5分必要だった、次は塩を控えめに…"],
    ["Stop cooking (forget progress)", "Dejar de cocinar (olvidar el progreso)", "調理をやめる（進み具合を消す）"],
    ["Stopped cooking", "Dejaste de cocinar", "調理をやめました"],
    ["Start over", "Empezar de nuevo", "最初からやり直す"],
    ["Leave cook mode (Esc) — your progress is kept", "Salir del modo cocina (Esc) — tu progreso se guarda", "調理モードを終了 (Esc) — 進み具合は保存されます"],
    ["Close / leave cook mode", "Cerrar / salir del modo cocina", "閉じる／調理モードを終了"],
    ["This cooking session has ended", "Esta sesión de cocina terminó", "この調理セッションは終了しました"],
    ["Cook mode: back a step", "Modo cocina: un paso atrás", "調理モード：1つ前の手順へ"],
    ["Cook mode: step done, next", "Modo cocina: paso listo, siguiente", "調理モード：手順完了、次へ"],
    ["Back to the recipe", "Volver a la receta", "レシピに戻る"],
    ["Open the recipe", "Abrir la receta", "レシピを開く"],
    ["Pause", "Pausar", "一時停止"],
    ["Resume", "Reanudar", "再開"],
    ["Stop", "Detener", "停止"],
    ["Time's up", "Se acabó el tiempo", "時間です"],
    ["Check it", "Revisa", "確認"],
    ["Timers with a range", "Temporizadores con rango", "範囲のあるタイマー"],
    ["Choose whether they start with the shorter or the longer time. With the shorter, when it rings you can add what's left up to the longer.", "Elige si empiezan con el tiempo menor o con el mayor. Si empiezan con el menor, al sonar puedes añadir el tiempo que falta hasta el mayor.", "短い時間と長い時間のどちらから始めるかを選びます。短い方なら、鳴ったときに長い方までの残り時間を追加できます。"],
    ["Shortest", "El menor", "短い方"],
    ["Longest", "El mayor", "長い方"],
    ["Alarm sound", "Sonido de la alarma", "アラーム音"],
    ["What a timer plays when it's done", "Lo que suena cuando termina un temporizador", "タイマー終了時に鳴る音"],
    ["Change the icon", "Cambiar el icono", "アイコンを変更"],
    ["Icon", "Icono", "アイコン"],
    ["An emoji or a picture of yours. Without one, lists show the dish photo or the first letter.", "Un emoji o una imagen tuya. Sin icono, las listas muestran la foto del plato o la primera letra.", "絵文字か自分の画像。なければ料理の写真か頭文字が表示されます。"],
    ["Another emoji", "Otro emoji", "ほかの絵文字"],
    ["Use a picture…", "Usar una imagen…", "画像を使う…"],
    ["No icon", "Sin icono", "アイコンなし"],
    ["Adding the picture…", "Añadiendo la imagen…", "画像を追加しています…"],
    ["Choose…", "Elegir…", "選ぶ…"],
    ["none chosen yet", "ninguna elegida todavía", "まだ選択なし"],
    ["Sound 1", "Sonido 1", "サウンド1"],
    ["Sound 2", "Sonido 2", "サウンド2"],
    ["Try", "Probar", "試聴"],
    ["Play it", "Escucharlo", "再生"],
    ["More time when a timer ends", "Más tiempo al terminar", "終了時に時間を追加"],
    ["A + button on the timer: add 1, 5, 10 minutes or your own", "Un botón + en el temporizador: añade 1, 5, 10 minutos o los que quieras", "タイマーに＋ボタン：1分・5分・10分、または好きな時間を追加"],
    ["Add more time", "Añadir más tiempo", "時間を追加"],
    ["Minutes to add", "Minutos a añadir", "追加する分数"],
    ["min", "min", "分"],
    ["Keep going to the long end", "Seguir hasta el tiempo máximo", "最長の時間まで続ける"],
    ["Cookbook timer", "Temporizador de Cookbook", "Cookbook タイマー"],

    // settings
    ["Home altitude", "Altitud de tu casa", "自宅の標高"],
    ["For boiling points and baking tips. 0 turns the tips off.", "Para puntos de ebullición y consejos de horneado. 0 apaga los consejos.", "沸点とお菓子・パン作りのヒントに使います。0 でヒントをオフにします。"],
    ["Altitude tips are off", "Los consejos de altitud están apagados", "標高のヒントはオフです"],
    ["Claude model", "Modelo de Claude", "Claude のモデル"],
    ["For the chat and for importing recipes", "Para el chat y para importar recetas", "チャットとレシピのインポートに使います"],
    ["Sonnet — quick and good (recommended)", "Sonnet — rápido y bueno (recomendado)", "Sonnet — 速くて高品質（おすすめ）"],
    ["Opus — most careful, slower", "Opus — el más cuidadoso, más lento", "Opus — 最も丁寧、やや遅い"],
    ["Haiku — fastest, simplest", "Haiku — el más rápido y simple", "Haiku — 最速でシンプル"],
    ["Claude model changed", "Modelo de Claude cambiado", "Claude のモデルを変更しました"],
    ["Units", "Unidades", "単位"],
    ["How amounts are shown everywhere", "Cómo se muestran las cantidades en todas partes", "分量の表示方法（全体）"],
    ["Look", "Apariencia", "外観"],
    ["Light or dark", "Claro u oscuro", "ライトまたはダーク"],
    ["Auto", "Automático", "自動"],
    ["Light", "Claro", "ライト"],
    ["Dark", "Oscuro", "ダーク"],
    ["Examples", "Ejemplos", "サンプル"],
    ["Add them", "Agregarlos", "追加する"],
    ["Remove examples", "Quitar ejemplos", "サンプルを削除"],
    ["You already have all of them", "Ya los tienes todos", "すでにすべてあります"],
    ["Recipe folder", "Carpeta de recetas", "レシピのフォルダー"],
    ["Language", "Idioma", "言語"],
    ["The language of the app. Your recipes stay as you wrote them.", "El idioma de la app. Tus recetas quedan tal como las escribiste.", "アプリの言語です。レシピは書いたままです。"],
    ["Translate measurement units too (cups, spoons, pinches…)", "Traducir también las unidades de medida (tazas, cucharas, pizcas…)", "計量単位も翻訳する（カップ、大さじ、ひとつまみ…）"],

    // phone, sharing
    ["Copy", "Copiar", "コピー"],
    ["Link copied", "Enlace copiado", "リンクをコピーしました"],
    ["New link (old one stops working)", "Enlace nuevo (el anterior deja de funcionar)", "新しいリンク（古いリンクは使えなくなります）"],
    ["New phone link made — scan it again on your phone", "Nuevo enlace creado — escanéalo otra vez en tu celular", "新しいリンクを作成しました。スマートフォンでもう一度スキャンしてください"],
    ["Scan this with the phone's camera. The phone must be on the same Wi-Fi as this computer. Handy in the kitchen: cook mode, timers and Claude all work there.", "Escanéalo con la cámara del celular. El celular debe estar en el mismo Wi-Fi que esta computadora. Práctico en la cocina: el modo cocina, los temporizadores y Claude funcionan ahí.", "スマートフォンのカメラでスキャンしてください。このコンピューターと同じ Wi-Fi に接続している必要があります。キッチンで便利：調理モード、タイマー、Claude が使えます。"],
    ["This computer isn't on a network right now, or the Cookbook was started with", "Esta computadora no está en una red ahora, o Cookbook se inició con", "このコンピューターは今ネットワークに接続されていないか、Cookbook が次のオプションで起動されています："],
    [". Connect to Wi-Fi and restart the Cookbook.", ". Conéctate al Wi-Fi y reinicia Cookbook.", "。Wi-Fi に接続して Cookbook を再起動してください。"],
    ["Share and export", "Compartir y exportar", "共有と書き出し"],
    ["Share as a cookbook file", "Compartir como archivo de recetario", "クックブックファイルとして共有"],
    ["Cookbook file (.cookbook.zip)", "Archivo de recetario (.cookbook.zip)", "クックブックファイル (.cookbook.zip)"],
    ["Cookbook file downloaded — send it to anyone with recipe-mcp", "Archivo de recetario descargado — envíalo a quien tenga recipe-mcp", "クックブックファイルをダウンロードしました。recipe-mcp を使っている人に送れます"],
    ["Markdown (.md)", "Markdown (.md)", "Markdown (.md)"],
    ["Markdown downloaded", "Markdown descargado", "Markdown をダウンロードしました"],
    ["The manuscript as plain text: edit it in any editor, or send it to an editor or publisher.", "El manuscrito como texto simple: edítalo en cualquier editor o envíalo a un editor o editorial.", "原稿をプレーンテキストで。どのエディターでも編集でき、編集者や出版社に送れます。"],
    ["Print or save as PDF…", "Imprimir o guardar como PDF…", "印刷または PDF で保存…"],
    ["Print-ready pages, each recipe starting on a new page. Opens a preview; choose “Save as PDF” or a printer.", "Páginas listas para imprimir, cada receta en una página nueva. Abre una vista previa; elige “Guardar como PDF” o una impresora.", "印刷用のページ。各レシピは新しいページから始まります。プレビューが開くので「PDF として保存」かプリンターを選んでください。"],
    ["Uses the book's house style. Draft recipes are included too; the counts are on the book page.", "Usa el estilo del libro. Las recetas en borrador también se incluyen; los totales están en la página del libro.", "本のハウススタイルを使います。下書きのレシピも含まれます。数は本のページに表示されています。"],
    ["Page size", "Tamaño de página", "用紙サイズ"],
    ["Letter", "Carta", "レター"],
    ["Title page", "Portada", "タイトルページ"],
    ["Contents", "Índice", "目次"],
    ["This list", "Esta lista", "このリスト"],
    ["Export · PDF, Markdown, package", "Exportar · PDF, Markdown, paquete", "書き出し · PDF、Markdown、パッケージ"],

    // import
    ["Paste text", "Pegar texto", "テキストを貼り付け"],
    ["From a link", "Desde un enlace", "リンクから"],
    ["Cookbook file", "Archivo de recetario", "クックブックファイル"],
    ["Read recipe", "Leer receta", "レシピを読み取る"],
    ["Paste a recipe from a website, a message, or your notes — ingredients and method in any format.", "Pega una receta de una página web, un mensaje o tus notas — ingredientes y preparación en cualquier formato.", "ウェブサイト、メッセージ、メモからレシピを貼り付けてください。材料と作り方の形式は自由です。"],
    ["Claude opens the page and reads only the recipe out of it.", "Claude abre la página y lee solo la receta.", "Claude がページを開き、レシピだけを読み取ります。"],
    ["Choose a cookbook file", "Elige un archivo de recetario", "クックブックファイルを選ぶ"],
    ["or drop it here · .cookbook.zip or a recipe .json", "o suéltalo aquí · .cookbook.zip o una receta .json", "またはここにドロップ · .cookbook.zip またはレシピの .json"],
    ["Reading recipes from text or links needs Claude Code on this computer.", "Leer recetas desde texto o enlaces necesita Claude Code en esta computadora.", "テキストやリンクからレシピを読み取るには、このコンピューターに Claude Code が必要です。"],
    ["Nothing is changed until you press Import.", "No se cambia nada hasta que pulses Importar.", "「インポート」を押すまで何も変更されません。"],
    ["You'll check it before it's saved.", "La revisarás antes de guardarla.", "保存する前に確認できます。"],
    ["Claude is reading the recipe…", "Claude está leyendo la receta…", "Claude がレシピを読んでいます…"],
    ["Couldn't read that file", "No se pudo leer ese archivo", "そのファイルを読み込めませんでした"],
    ["Drop photos, a .cookbook.zip or a recipe .json file", "Suelta fotos, un .cookbook.zip o un archivo .json de receta", "写真、.cookbook.zip、またはレシピの .json ファイルをドロップしてください"],
    ["Drop a .cookbook.zip or a recipe .json file (open a recipe to drop photos on it)", "Suelta un .cookbook.zip o un archivo .json de receta (abre una receta para soltar fotos en ella)", ".cookbook.zip またはレシピの .json をドロップしてください（写真はレシピを開いてからドロップ）"],
    ["Files", "Archivos", "ファイル"],

    // books
    ["Books", "Libros", "本"],
    ["Book", "Libro", "本"],
    ["New book", "Libro nuevo", "新しい本"],
    ["Create book", "Crear libro", "本を作成"],
    ["Open the book", "Abrir el libro", "本を開く"],
    ["Delete this book", "Eliminar este libro", "この本を削除"],
    ["This book isn't here any more", "Este libro ya no está aquí", "この本はもうありません"],
    ["No book matches.", "Ningún libro coincide.", "一致する本はありません。"],
    ["A book gathers your recipes into chapters. Each recipe you add becomes the book's own copy, so you can edit it for the publisher (house style, headnotes) without changing the family version.", "Un libro reúne tus recetas en capítulos. Cada receta que agregas se vuelve una copia propia del libro, así puedes editarla para la editorial (estilo, introducciones) sin cambiar la versión familiar.", "本はレシピを章にまとめます。追加したレシピは本専用のコピーになるので、家庭のレシピを変えずに出版用（ハウススタイル、紹介文）に編集できます。"],
    ["A book needs at least one chapter", "Un libro necesita al menos un capítulo", "本には少なくとも1つの章が必要です"],
    ["Book title", "Título del libro", "本のタイトル"],
    ["Title", "Título", "タイトル"],
    ["Subtitle", "Subtítulo", "サブタイトル"],
    ["Author", "Autor", "著者"],
    ["Your name", "Tu nombre", "あなたの名前"],
    ["Introduction", "Introducción", "はじめに"],
    ["The first pages of the book: why these recipes, who they're for…", "Las primeras páginas del libro: por qué estas recetas, para quién son…", "本の最初のページ：なぜこのレシピなのか、誰のためか…"],
    ["Chapters · one per line (you can change them later)", "Capítulos · uno por línea (puedes cambiarlos después)", "章 · 1行に1つ（あとで変更できます）"],
    ["Chapter title", "Título del capítulo", "章のタイトル"],
    ["Add chapter", "Agregar capítulo", "章を追加"],
    ["Delete chapter", "Eliminar capítulo", "章を削除"],
    ["Move chapter up", "Subir capítulo", "章を上へ移動"],
    ["To the chapter", "Al capítulo", "章へ"],
    ["Add recipes", "Agregar recetas", "レシピを追加"],
    ["Add recipes…", "Agregar recetas…", "レシピを追加…"],
    ["Drag recipes here, or add some.", "Arrastra recetas aquí, o agrega algunas.", "ここにレシピをドラッグするか、追加してください。"],
    ["Every recipe is already in this book.", "Todas las recetas ya están en este libro.", "すべてのレシピがすでにこの本に入っています。"],
    ["The book gets its own copy of each.", "El libro recibe su propia copia de cada una.", "本にはそれぞれのコピーが入ります。"],
    ["Book created — now add recipes to its chapters", "Libro creado — ahora agrega recetas a sus capítulos", "本を作成しました。章にレシピを追加してください"],
    ["Status", "Estado", "ステータス"],
    ["Draft", "Borrador", "下書き"],
    ["Edited", "Editada", "編集済み"],
    ["Ready", "Lista", "完成"],
    ["in the book", "en el libro", "本に収録"],
    ["no headnote", "sin introducción", "紹介文なし"],
    ["family recipe changed", "la receta familiar cambió", "家庭のレシピが変更されました"],
    ["House style", "Estilo del libro", "ハウススタイル"],
    ["House style…", "Estilo del libro…", "ハウススタイル…"],
    ["House style saved", "Estilo del libro guardado", "ハウススタイルを保存しました"],
    ["Save house style", "Guardar estilo del libro", "ハウススタイルを保存"],
    ["Publisher's guidelines", "Pautas de la editorial", "出版社のガイドライン"],
    ["Paste the publisher's style sheet: voice, ingredient order, how to write times, spelling (UK/US), what a headnote should say…", "Pega la guía de estilo de la editorial: tono, orden de ingredientes, cómo escribir los tiempos, ortografía, qué debe decir una introducción…", "出版社のスタイルシートを貼り付けてください：文体、材料の順番、時間の書き方、表記、紹介文の内容…"],
    ["Editor's notes", "Notas del editor", "編集メモ"],
    ["· private, never printed", "· privadas, nunca se imprimen", "· 非公開、印刷されません"],
    ["Private: tester feedback, questions for the publisher · never printed", "Privadas: comentarios de quienes probaron la receta, preguntas para la editorial · nunca se imprimen", "非公開：試作者の感想、出版社への質問 · 印刷されません"],
    ["Headnote · the short introduction printed above the recipe", "Introducción · el texto corto impreso sobre la receta", "紹介文 · レシピの上に印刷される短い文"],
    ["Why this recipe matters, when to make it, what makes it work…", "Por qué importa esta receta, cuándo hacerla, qué la hace funcionar…", "このレシピの大切さ、作るタイミング、うまくいくコツ…"],
    ["Edit for the book", "Editar para el libro", "本用に編集"],
    ["Remove from the book", "Quitar del libro", "本から削除"],
    ["Open the family recipe", "Abrir la receta familiar", "家庭のレシピを開く"],
    ["From your family recipe", "De tu receta familiar", "家庭のレシピから"],
    ["Update this edition from it", "Actualizar esta edición desde ella", "この版を家庭のレシピから更新"],
    ["Updated from your family recipe — headnote kept, status back to draft", "Actualizada desde tu receta familiar — se conservó la introducción, el estado vuelve a borrador", "家庭のレシピから更新しました。紹介文はそのまま、ステータスは下書きに戻りました"],
    ["Updated with the latest changes", "Actualizada con los últimos cambios", "最新の変更で更新しました"],
    ["Marked ready for the publisher", "Marcada como lista para la editorial", "出版社向けに完成としました"],
    ["Bread at Altitude", "Pan en la altura", "高地のパン"],
    ["Everyday bread at 2850 m", "Pan de todos los días a 2850 m", "標高2850mの毎日のパン"],

    // Claude panel (works only with Claude Code installed)
    ["Message to Claude", "Mensaje para Claude", "Claude へのメッセージ"],
    ["Ask, or ask for a change…", "Pregunta, o pide un cambio…", "質問や変更の依頼…"],
    ["Send (Enter)", "Enviar (Enter)", "送信 (Enter)"],
    ["Enter to send · Shift+Enter for a new line", "Enter para enviar · Shift+Enter para una línea nueva", "Enter で送信 · Shift+Enter で改行"],
    ["New conversation", "Conversación nueva", "新しい会話"],
    ["Close (A)", "Cerrar (A)", "閉じる (A)"],
    ["Reads and changes your recipes · every change can be undone", "Lee y cambia tus recetas · cada cambio se puede deshacer", "レシピを読んで変更します · すべての変更は元に戻せます"],
    ["Claude can read every recipe, convert and scale with the cookbook's own maths, write new recipes and edit the ones you have.", "Claude puede leer cada receta, convertir y escalar con los cálculos del recetario, escribir recetas nuevas y editar las que tienes.", "Claude はすべてのレシピを読み、クックブックの計算で換算・スケーリングし、新しいレシピを書いたり既存のレシピを編集したりできます。"],
    ["Claude Code isn't installed here", "Claude Code no está instalado aquí", "Claude Code はここにインストールされていません"],
    ["The chat uses Claude Code on this computer, with your recipes connected. Install it from", "El chat usa Claude Code en esta computadora, conectado a tus recetas. Instálalo desde", "チャットはこのコンピューターの Claude Code をレシピとつないで使います。インストール元："],
    [", sign in once with", ", inicia sesión una vez con", "、一度サインインしてください："],
    ["in a terminal, then reload this page.", "en una terminal, y luego recarga esta página.", "（ターミナルで）その後このページを再読み込みしてください。"],
    ["Everything else in the Cookbook works without it.", "Todo lo demás en Cookbook funciona sin él.", "Cookbook のその他の機能はなくても使えます。"],
    ["No answer came back. Try again?", "No llegó respuesta. ¿Intentar de nuevo?", "応答がありませんでした。もう一度試しますか？"],
    ["Claude's change is undone", "El cambio de Claude se deshizo", "Claude の変更を元に戻しました"],
    ["What would you like to change?", "¿Qué te gustaría cambiar?", "何を変更しますか？"],
    ["What to do…", "Qué hacer…", "やること…"],
    ["What it shows, or a tip for this moment…", "Qué muestra, o un consejo para este momento…", "写っているもの、またはこの場面のコツ…"],

    // keyboard shortcuts dialog
    ["Enter", "Enter", "Enter"],
    ["Esc", "Esc", "Esc"],
    ["Escape", "Escape", "Escape"],
    ["Space", "Espacio", "スペース"],
    ["Space / →", "Espacio / →", "スペース / →"],
    ["Backspace", "Retroceso", "バックスペース"],
    ["Ctrl S", "Ctrl S", "Ctrl S"],

    // texts that come from the server
    ["Eggs and other whole items: round to whole units and adjust liquid slightly.", "Huevos y otros ingredientes enteros: redondea a unidades enteras y ajusta un poco el líquido.", "卵などの丸ごとの材料：整数に丸め、水分を少し調整してください。"],
    ["Baking time barely changes with batch size — it tracks the depth/thickness in the pan, not the total volume. Use a bigger pan or more pans, and check doneness.", "El tiempo de horneado casi no cambia con la cantidad — depende de la altura o el grosor en el molde, no del volumen total. Usa un molde más grande o más moldes, y revisa el punto.", "焼き時間は量ではほとんど変わりません。型の中の深さ・厚みで決まります。大きい型や複数の型を使い、焼き加減を確認してください。"],
    ["Salt, spices, extracts and strong aromatics (garlic, chilli): scale to about 75-90% first, then adjust to taste — they can overpower when scaled up.", "Sal, especias, extractos y aromáticos fuertes (ajo, ají): escala primero a un 75-90 % y luego ajusta al gusto — al aumentar pueden dominar.", "塩、スパイス、エキス、強い香味野菜（にんにく、唐辛子）：まず75〜90%にして、味を見て調整してください。増やすと強くなりすぎることがあります。"],
    ["Leavening (baking powder/soda/yeast): for big scale-ups, reduce ~10-15% below linear or it can over-rise then collapse.", "Leudantes (polvo de hornear, bicarbonato, levadura): al aumentar mucho, reduce ~10-15 % por debajo de lo proporcional o puede subir de más y luego hundirse.", "膨張剤（ベーキングパウダー、重曹、イースト）：大幅に増やす場合は比例より10〜15%ほど減らしてください。膨らみすぎてしぼむことがあります。"],
    ["Mixing/cooking times grow; mix in batches if your bowl/pan is small.", "Los tiempos de mezclado y cocción aumentan; mezcla por partes si tu bol u olla es pequeño.", "混ぜる・加熱する時間が長くなります。ボウルや鍋が小さい場合は分けて混ぜてください。"],
    ["Scaling down: leavening and salt scale fine, but very small egg fractions are awkward — beat an egg and weigh out the fraction.", "Al reducir: los leudantes y la sal escalan bien, pero fracciones muy pequeñas de huevo son incómodas — bate un huevo y pesa la parte que necesitas.", "減らす場合：膨張剤と塩はそのまま比例で大丈夫ですが、卵の少量は扱いにくいので、溶き卵にして必要な分を量ってください。"],
    ["Baker's-percentage ingredients (flour, water, salt by weight) scale linearly and are safe to multiply directly.", "Los ingredientes en % panadero (harina, agua, sal por peso) escalan de forma proporcional y se pueden multiplicar directamente.", "ベーカーズパーセントの材料（重さで量る粉・水・塩）は比例で増減でき、そのまま掛け算して大丈夫です。"],
    ["Something went wrong, help me rescue it", "Algo salió mal, ayúdame a rescatarlo", "失敗しました。立て直すのを手伝って"],

    // suggested questions for Claude
    ["What can I make with eggs, flour and milk?", "¿Qué puedo hacer con huevos, harina y leche?", "卵と小麦粉と牛乳で何が作れる？"],
    ["Which recipes are good for a beginner?", "¿Qué recetas son buenas para principiantes?", "初心者向けのレシピはどれ？"],
    ["Plan three dinners from my cookbook", "Planea tres cenas con mi recetario", "クックブックから夕食を3日分考えて"],
    ["Add my favourite banana bread: 3 ripe bananas, 250 g flour…", "Agrega mi pan de banano favorito: 3 bananos maduros, 250 g de harina…", "お気に入りのバナナブレッドを追加：熟したバナナ3本、小麦粉250g…"],
    ["Adjust this recipe for my altitude", "Ajusta esta receta a mi altitud", "このレシピを私の標高に合わせて"],
    ["Convert this recipe to cups and spoons, and save it", "Convierte esta receta a tazas y cucharas, y guárdala", "このレシピをカップとスプーンに換算して保存して"],
    ["Make a vegetarian version as a new recipe", "Haz una versión vegetariana como receta nueva", "ベジタリアン版を新しいレシピとして作って"],
    ["What can I use instead of one of the ingredients?", "¿Qué puedo usar en lugar de uno de los ingredientes?", "材料の1つを何で代用できる？"],
    ["I'm missing one ingredient — what can I use instead?", "Me falta un ingrediente — ¿qué puedo usar en su lugar?", "材料が1つ足りない。代わりに何が使える？"],
    ["How do I know when it's ready?", "¿Cómo sé cuándo está listo?", "できあがりはどう見分ける？"],
    ["Edit this recipe to the house style and mark it edited", "Edita esta receta al estilo del libro y márcala como editada", "このレシピをハウススタイルに合わせて編集し、編集済みにして"],
    ["Write a headnote for this recipe", "Escribe una introducción para esta receta", "このレシピの紹介文を書いて"],
    ["Make the method clearer for a first-time cook", "Haz la preparación más clara para alguien que cocina por primera vez", "初めての人にも分かりやすい作り方にして"],
    ["What's different from my family recipe?", "¿Qué es diferente de mi receta familiar?", "家庭のレシピと何が違う？"],
    ["Check the whole book against the house style and list what to fix", "Revisa todo el libro según el estilo y enumera qué corregir", "本全体をハウススタイルと照らし合わせて直す点を挙げて"],
    ["Write headnotes for recipes that don't have one", "Escribe introducciones para las recetas que no tienen", "紹介文のないレシピに紹介文を書いて"],
    ["Suggest a better chapter order", "Sugiere un mejor orden de capítulos", "より良い章の順番を提案して"],
    ["Draft the book's introduction", "Redacta la introducción del libro", "本の「はじめに」の下書きを書いて"],
    ["or ask Claude to write them.", "o pide a Claude que las escriba.", "または Claude に書いてもらいましょう。"],
  ];

  // shorter words where room is tight: the bar under the recipe list
  const SHORT = new Map(L < 0 ? [] : [
    ["New book", ["Nuevo", "新しい本"][L]],
  ]);

  /* -------------------------------------------------------------- yields
     What a recipe makes. The recipe keeps the English word (the app's own), and
     you see and type it in your language. [en, en plural, es, es plural, ja counter] */
  const YIELDS = [
    ["serving", "servings", "porción", "porciones", "人分"],
    ["loaf", "loaves", "pan", "panes", "斤"],
    ["cookie", "cookies", "galleta", "galletas", "枚"],
    ["muffin", "muffins", "muffin", "muffins", "個"],
    ["pizza", "pizzas", "pizza", "pizzas", "枚"],
    ["cake", "cakes", "torta", "tortas", "台"],
    ["batch", "batches", "tanda", "tandas", "回分"],
    ["jar", "jars", "frasco", "frascos", "瓶"],
    ["piece", "pieces", "pieza", "piezas", "個"],
  ];
  const yieldWord = (en, n) => {
    const y = YIELDS.find((x) => x[0] === en || x[1] === en);
    if (!y || L < 0) return null;
    if (L === 1) return y[4];
    return (n === undefined ? en === y[1] : amountOf(n) > 1 || amountOf(n) === 0) ? y[3] : y[2];
  };

  /* ------------------------------------------------------------ patterns
     Texts with numbers or names in them. A group written @n is translated too. */
  const pl = (n, one, many) => (Number(n) === 1 ? one : many);
  // "1 h 30 min" → "1 h 30 min" / "1時間30分"; "20–30 min" → "20〜30分"; "2 days" → "2 días" / "2日"
  function durText(t) {
    if (L === 0) return t.replace(/\b(\d+) days\b/g, "$1 días").replace(/\b1 day\b/g, "1 día").replace(/–(\d+) days\b/g, "–$1 días");
    return t.replace(/(\d+)\s*days?\b/g, "$1日").replace(/(\d+)\s*h\b/g, "$1時間").replace(/(\d+)\s*min\b/g, "$1分")
      .replace(/\s*[–-]\s*/g, "〜").replace(/\s+/g, "");
  }
  const PATTERNS = [
    [new RegExp(`^([\\d.,½¼¾⅓⅔]+) (${YIELDS.flatMap((y) => y.slice(0, 2)).join("|")})$`), (m) => `${m[1]} ${yieldWord(m[2], m[1])}`, (m) => `${m[1]}${yieldWord(m[2], m[1])}`],
    [/^(\d+) recipes?$/, (m) => `${m[1]} ${pl(m[1], "receta", "recetas")}`, (m) => `${m[1]}件のレシピ`],
    [/^(\d+) ingredients?$/, (m) => `${m[1]} ${pl(m[1], "ingrediente", "ingredientes")}`, (m) => `材料${m[1]}品`],
    [/^(\d+) steps?$/, (m) => `${m[1]} ${pl(m[1], "paso", "pasos")}`, (m) => `${m[1]}手順`],
    [/^(\d+) groups?$/, (m) => `${m[1]} ${pl(m[1], "grupo", "grupos")}`, (m) => `${m[1]}グループ`],
    [/^(\d+) photos?$/, (m) => `${m[1]} ${pl(m[1], "foto", "fotos")}`, (m) => `写真${m[1]}枚`],
    [/^(\d+) draft$/, (m) => `${m[1]} en borrador`, (m) => `下書き${m[1]}`],
    [/^(\d+) edited$/, (m) => `${m[1]} ${pl(m[1], "editada", "editadas")}`, (m) => `編集済み${m[1]}`],
    [/^(\d+) ready$/, (m) => `${m[1]} ${pl(m[1], "lista", "listas")}`, (m) => `完成${m[1]}`],
    [/^(\d+) min ago$/, (m) => `hace ${m[1]} min`, (m) => `${m[1]}分前`],
    [/^(\d+) h ago$/, (m) => `hace ${m[1]} h`, (m) => `${m[1]}時間前`],
    [/^(\d+) days ago$/, (m) => `hace ${m[1]} días`, (m) => `${m[1]}日前`],
    [/^Updated (.+)$/, (m) => `Actualizada ${tr(m[1])}`, (m) => `${tr(m[1])}に更新`],
    // times and ranges: "20 min", "1 h 30 min", "20–30 min", "1–2 h", "45 min – 1 h", "2 days"
    [/^\d+(?:\s*(?:days?|h|min|–|-)\s*\d*)*\s*(?:days?|h|min)$/, (m) => durText(m[0]), (m) => durText(m[0])],
    [/^Source: (.+)$/, (m) => `Fuente: ${m[1]}`, (m) => `出典：${m[1]}`],
    [/^(\d+) h (\d+)$/, (m) => `${m[1]} h ${m[2]}`, (m) => `${m[1]}時間${m[2]}分`],
    [/^(\d+)-(\d+) (min|h)$/, (m) => `${m[1]}-${m[2]} ${m[3]}`, (m) => `${m[1]}〜${m[2]}${m[3] === "h" ? "時間" : "分"}`],
    [/^“(.+)” isn't a time — try .*$/, (m) => `“${m[1]}” no es un tiempo — prueba “45 min”, “1 h 30” o “20-30 min”`, (m) => `「${m[1]}」は時間として読めません。「45 min」「1 h 30」「20-30 min」のように書いてください`],
    [/^(.+) is longer than two weeks — is that right\?$/, (m) => `${durText(m[1])} es más de dos semanas — ¿está bien?`, (m) => `${durText(m[1])}は2週間より長いです。合っていますか？`],
    [/^prep (.+)$/, (m) => `prep. ${tr(m[1])}`, (m) => `下ごしらえ ${tr(m[1])}`],
    [/^(\d+) of (\d+) ready$/, (m) => `${m[1]} de ${m[2]} ${pl(m[2], "lista", "listas")}`, (m) => `${m[2]}品中${m[1]}品完了`],
    [/^Continue cooking · step (\d+)$/, (m) => `Seguir cocinando · paso ${m[1]}`, (m) => `調理を続ける · 手順 ${m[1]}`],
    [/^You're cooking this · step (\d+) of (\d+)(.*)$/, (m) => `Estás cocinando esto · paso ${m[1]} de ${m[2]}${m[3]}`, (m) => `調理中 · 手順 ${m[1]}/${m[2]}${m[3]}`],
    [/^Step (\d+) of (\d+)$/, (m) => `Paso ${m[1]} de ${m[2]}`, (m) => `手順 ${m[1]}/${m[2]}`],
    [/^Step (\d+)$/, (m) => `Paso ${m[1]}`, (m) => `手順 ${m[1]}`],
    [/^· step (\d+)$/, (m) => `· paso ${m[1]}`, (m) => `· 手順 ${m[1]}`],
    [/^Ingredients · (\d+)\/(\d+)$/, (m) => `Ingredientes · ${m[1]}/${m[2]}`, (m) => `材料 · ${m[1]}/${m[2]}`],
    [/^At your altitude \((.+) m\)$/, (m) => `A tu altitud (${m[1]} m)`, (m) => `あなたの標高（${m[1]} m）`],
    [/^Altitude set to (.+) m$/, (m) => `Altitud fijada en ${m[1]} m`, (m) => `標高を ${m[1]} m に設定しました`],
    [/^Scaling ×(.+) — worth knowing$/, (m) => `Escalando ×${m[1]} — bueno saber`, (m) => `×${m[1]} にする場合の注意点`],
    [/^([\d.,]+) g in all$/, (m) => `${m[1]} g en total`, (m) => `合計 ${m[1]} g`],
    [/^Added (\d+) recipes?( and the demo book)?$/, (m) => `Se agregaron ${m[1]} recetas${m[2] ? " y el libro de demostración" : ""}`, (m) => `レシピを${m[1]}件${m[2] ? "とデモの本を" : ""}追加しました`],
    [/^Added (\d+) recipes? to the book$/, (m) => `Se agregaron ${m[1]} ${pl(m[1], "receta", "recetas")} al libro`, (m) => `本にレシピを${m[1]}件追加しました`],
    [/^Added (\d+) ingredients — check the amounts$/, (m) => `Se agregaron ${m[1]} ingredientes — revisa las cantidades`, (m) => `材料を${m[1]}品追加しました。分量を確認してください`],
    [/^Add (\d+) starter recipes$/, (m) => `Agregar ${m[1]} recetas de ejemplo`, (m) => `サンプルレシピ${m[1]}件を追加`],
    [/^(\d+) staple recipes and a demo book, for trying things out$/, (m) => `${m[1]} recetas básicas y un libro de demostración, para probar`, (m) => `お試し用の定番レシピ${m[1]}件とデモの本`],
    [/^(\d+) examples? (?:is|are) in your cookbook \(recipes and a demo book\)\. Remove them to keep only your own; examples you've changed stay\.$/, (m) => `Hay ${m[1]} ejemplos en tu recetario (recetas y un libro de demostración). Quítalos para quedarte solo con los tuyos; los ejemplos que cambiaste se quedan.`, (m) => `クックブックにサンプルが${m[1]}件あります（レシピとデモの本）。削除すると自分のレシピだけになります。変更したサンプルは残ります。`],
    [/^Start with (\d+) tried-and-tested staples \(bread, pizza dough, pancakes, sauces…\) and a demo book, write your own, or let Claude read one from a link\.$/, (m) => `Empieza con ${m[1]} recetas básicas probadas (pan, masa de pizza, panqueques, salsas…) y un libro de demostración, escribe las tuyas o deja que Claude lea una desde un enlace.`, (m) => `定番レシピ${m[1]}件（パン、ピザ生地、パンケーキ、ソース…）とデモの本から始めるか、自分で書くか、Claude にリンクから読み取ってもらいましょう。`],
    [/^Saved “(.+)”$/, (m) => `Se guardó “${m[1]}”`, (m) => `「${m[1]}」を保存しました`],
    [/^Deleted “(.+)”$/, (m) => `Se eliminó “${m[1]}”`, (m) => `「${m[1]}」を削除しました`],
    [/^Made “(.+)”$/, (m) => `Se creó “${m[1]}”`, (m) => `「${m[1]}」を作成しました`],
    [/^Deleted the book “(.+)” — your recipes are untouched$/, (m) => `Se eliminó el libro “${m[1]}” — tus recetas no se tocaron`, (m) => `本「${m[1]}」を削除しました。レシピはそのままです`],
    [/^Took “(.+)” out of the book \(your family recipe stays\)$/, (m) => `Se quitó “${m[1]}” del libro (tu receta familiar se queda)`, (m) => `「${m[1]}」を本から外しました（家庭のレシピは残ります）`],
    [/^Your family recipe “(.+)” changed after you added it to this book\.$/, (m) => `Tu receta familiar “${m[1]}” cambió después de agregarla a este libro.`, (m) => `家庭のレシピ「${m[1]}」は、この本に追加した後に変更されました。`],
    [/^How “(.+)” prints\. The export converts amounts and oven temperatures for you; Claude follows the guidelines when it edits\.$/, (m) => `Cómo se imprime “${m[1]}”. La exportación convierte las cantidades y las temperaturas del horno; Claude sigue las pautas cuando edita.`, (m) => `「${m[1]}」の印刷のされ方。書き出し時に分量とオーブン温度は換算されます。Claude は編集時にガイドラインに従います。`],
    [/^That's every step of (.+)\. Anything to remember for next time\?$/, (m) => `Esos son todos los pasos de ${m[1]}. ¿Algo que recordar para la próxima vez?`, (m) => `${m[1]}の手順はこれで全部です。次回のために覚えておくことはありますか？`],
    [/^Editing the edition in “(.*)” · your family recipe stays as it is$/, (m) => `Editando la edición de “${m[1]}” · tu receta familiar queda como está`, (m) => `「${m[1]}」の版を編集中 · 家庭のレシピはそのままです`],
    [/^Share with someone who uses recipe-mcp: they import it and get every recipe(, and the book)?\.$/, (m) => `Compártelo con alguien que use recipe-mcp: lo importa y recibe todas las recetas${m[1] ? ", y el libro" : ""}.`, (m) => `recipe-mcp を使っている人と共有できます。インポートするとすべてのレシピ${m[1] ? "と本" : ""}が入ります。`],
    [/^The link has a private key in it, so only people you give it to can open your cookbook \(and use Claude through it\)\. If it doesn't open on the phone, the computer's firewall may be blocking port (\d+)\.$/, (m) => `El enlace tiene una clave privada, así que solo quien lo reciba de ti puede abrir tu recetario (y usar Claude a través de él). Si no abre en el celular, puede que el firewall de la computadora esté bloqueando el puerto ${m[1]}.`, (m) => `リンクには秘密のキーが含まれているので、リンクを渡した人だけがクックブックを開けます（Claude も使えます）。スマートフォンで開けない場合、コンピューターのファイアウォールがポート ${m[1]} をブロックしている可能性があります。`],
    [/^Timer started · (.+)$/, (m) => `Temporizador iniciado · ${m[1]}`, (m) => `タイマー開始 · ${m[1]}`],
    [/^Start a (.+) timer$/, (m) => `Iniciar un temporizador de ${tr(m[1])}`, (m) => `${tr(m[1])}のタイマーを開始`],
    [/^\+(\d+) (min|s)$/, (m) => `+${m[1]} ${m[2]}`, (m) => `+${m[1]}${m[2] === "s" ? "秒" : "分"}`],
    [/^(.+) — check it$/, (m) => `${m[1]} — revisa`, (m) => `${m[1]} — 様子を見て`],
    [/^(.+) — time's up$/, (m) => `${m[1]} — se acabó el tiempo`, (m) => `${m[1]} — 時間です`],
    [/^The (\d+) shown(.*)$/, (m) => `Las ${m[1]} que se ven${m[2]}`, (m) => `表示中の${m[1]}件${m[2]}`],
    [/^All (\d+)$/, (m) => `Todas (${m[1]})`, (m) => `すべて（${m[1]}）`],
    [/^(\d+) chosen$/, (m) => `${m[1]} ${pl(m[1], "elegida", "elegidas")}`, (m) => `${m[1]}件選択`],
    [/^Photo (\d+) of (\d+)$/, (m) => `Foto ${m[1]} de ${m[2]}`, (m) => `写真 ${m[1]}/${m[2]}`],
    [/^Add a photo of step (\d+)$/, (m) => `Agregar una foto del paso ${m[1]}`, (m) => `手順${m[1]}の写真を追加`],
    [/^\+(\d+) more$/, (m) => `+${m[1]} más`, (m) => `他${m[1]}件`],
    [/^Chapter (\d+)$/, (m) => `Capítulo ${m[1]}`, (m) => `第${m[1]}章`],
    [/^As written: (.+)$/, (m) => `Como está escrita: ${m[1]}`, (m) => `原文：${m[1]}`],
    [/^(\d+) already in your cookbook — choose for each above\.$/, (m) => `${m[1]} ya ${pl(m[1], "está", "están")} en tu recetario — elige para cada una arriba.`, (m) => `${m[1]}件はすでにクックブックにあります。上でそれぞれ選んでください。`],
    [/^Cookbook (.+) · recipe-mcp$/, (m) => `Cookbook ${m[1]} · recipe-mcp`, (m) => `Cookbook ${m[1]} · recipe-mcp`],
    [/^Section, e\.g\. (.+)$/, (m) => `Sección, p. ej. ${tr(m[1])}`, (m) => `セクション（例：${tr(m[1])}）`],
    [/^Insert (.+) here$/, (m) => `Insertar ${tr(m[1].toLowerCase())} aquí`, (m) => `ここに${tr(m[1].toLowerCase())}を挿入`],
    [/^(Step|Ingredient|Section) here$/, (m) => `${tr(m[1])} aquí`, (m) => `ここに${tr(m[1])}`],
    [/^Save a copy for (.+)$/, (m) => `Guardar una copia para ${tr(m[1])}`, (m) => `${tr(m[1])}のコピーを保存`],
    [/^Usually 10–40 seconds(, a bit longer for big pages)?\.$/, (m) => `Normalmente 10–40 segundos${m[1] ? ", un poco más en páginas grandes" : ""}.`, (m) => `通常10〜40秒${m[1] ? "（大きなページはもう少し）" : ""}です。`],
    [/^Reading (.+)…$/, (m) => `Leyendo ${m[1]}…`, (m) => `${m[1]}を読み込んでいます…`],
    [/^Something went wrong \((\d+)\)$/, (m) => `Algo salió mal (${m[1]})`, (m) => `問題が発生しました（${m[1]}）`],
    [/^Removed (.+?)( · kept (\d+) you changed)?$/, (m) => `Se quitó ${m[1].replace(/(\d+) example recipes?/, "$1 recetas de ejemplo").replace(" and ", " y ").replace("the demo book", "el libro de demostración").replace("the examples", "los ejemplos")}${m[2] ? ` · se conservaron ${m[3]} que cambiaste` : ""}`, (m) => `${m[1].replace(/(\d+) example recipes?/, "サンプルレシピ$1件").replace(" and ", "と").replace("the demo book", "デモの本").replace("the examples", "サンプル")}を削除しました${m[2] ? ` · 変更した${m[3]}件は残しました` : ""}`],
    [/^Remove (.+)$/, (m) => `Quitar ${m[1]}`, (m) => `${m[1]}を削除`],
    [/^Imported (\d+) recipes?(.*)$/, (m) => `Se importaron ${m[1]} ${pl(m[1], "receta", "recetas")}${m[2].replace(" and a book", " y un libro")}`, (m) => `レシピを${m[1]}件インポートしました${m[2].replace(" and a book", "（本も）")}`],
  ];

  /* --------------------------------------------------------------- units */
  // [english forms] → [es singular, es plural, ja]; ja `pre` units go before the number (大さじ2)
  const UNITS = [
    [["cup", "cups"], "taza", "tazas", "カップ", true],
    [["tbsp", "tablespoon", "tablespoons"], "cda.", "cdas.", "大さじ", true],
    [["tsp", "teaspoon", "teaspoons"], "cdta.", "cdtas.", "小さじ", true],
    [["pinch", "pinches"], "pizca", "pizcas", "つまみ"],
    [["dash", "dashes"], "chorrito", "chorritos", "少々"],
    [["clove", "cloves"], "diente", "dientes", "かけ"],
    [["slice", "slices"], "rebanada", "rebanadas", "枚"],
    [["can", "cans"], "lata", "latas", "缶"],
    [["stick", "sticks"], "barra", "barras", "本"],
    [["leaf", "leaves"], "hoja", "hojas", "枚"],
    [["sprig", "sprigs"], "ramita", "ramitas", "枝"],
    [["loaf", "loaves"], "hogaza", "hogazas", "斤"],
    [["to taste"], "al gusto", "al gusto", "適量"],
    [["oz", "ounce", "ounces"], "oz", "oz", "オンス"],
    [["lb", "lbs", "pound", "pounds"], "lb", "lb", "ポンド"],
    [["fl oz", "floz", "fl_oz"], "oz líq.", "oz líq.", "液量オンス"],
    [["quart", "quarts", "qt"], "cuarto", "cuartos", "クォート"],
    [["pint", "pints", "pt"], "pinta", "pintas", "パイント"],
  ];
  const UNIT_MAP = new Map();
  // English "cup" is singular and "cups" plural; "tbsp", "oz" are both, so the amount decides
  const INVARIANT = new Set(["tbsp", "tsp", "oz", "lb", "lbs", "fl oz", "floz", "fl_oz", "qt", "pt", "to taste"]);
  for (const [forms, one, many, ja, pre] of UNITS) forms.forEach((f, i) => UNIT_MAP.set(f, { one, many, ja, pre: !!pre, plural: INVARIANT.has(f) ? null : i > 0 }));
  const FRAC = { "½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": 0.125, "⅜": 0.375, "⅝": 0.625, "⅞": 0.875 };
  const amountOf = (s) => String(s || "").replace(/[\d.,]+|[½¼¾⅓⅔⅛⅜⅝⅞]/g, (x) => ` ${FRAC[x] ?? parseFloat(x.replace(",", "."))} `)
    .split(/\s+/).reduce((a, x) => a + (parseFloat(x) || 0), 0);
  const unitWord = (w, amount) => {
    let u = UNIT_MAP.get(w.toLowerCase());
    if (!u) {   // written by hand in Spanish or Japanese ("Diente")
      if (LANG === "ja" && BACK_UNIT.get(fold(w)) === "count") return "個";
      u = UNIT_MAP.get(BACK_UNIT.get(fold(w)));
      if (!u) return null;
      u = { ...u, plural: null };
    }
    if (LANG === "ja") return u.ja;
    const many = u.plural !== null ? u.plural : amountOf(amount) > 1;
    return many ? u.many : u.one;
  };
  const UNIT_RE = new RegExp(`(^|[\\s\\d½¼¾⅓⅔⅛⅜⅝⅞])(${[...UNIT_MAP.keys()].sort((a, b) => b.length - a.length).map((k) => k.replace(/ /g, "\\s")).join("|")})(?=$|[\\s.,;)])`, "gi");
  // "1 ½ cups" → "1 ½ tazas" · ja: "大さじ1 ½", "2かけ"
  function unitsInText(s, amount) {
    if (!UNITS_ON) return s;
    if (L < 0) return enText(s);
    if (LANG === "ja") {
      const m = s.match(/^(≈\s*)?([\d½¼¾⅓⅔⅛⅜⅝⅞.,/ ]+?)\s*(cups?|tbsp|tablespoons?|tsp|teaspoons?)$/i);
      if (m) return `${m[1] || ""}${unitWord(m[3])}${m[2].trim()}`;
    }
    return s.replace(UNIT_RE, (all, pre, w, at) => { const t = unitWord(w.replace(/\s+/g, " "), amount ?? s.slice(0, at + pre.length)); return t ? pre + t : all; })
      .replace(/(\d)\s+(?=[かけ枚缶本枝斤つまみ])/g, "$1");
  }

  /* ---------------------------------------- the editor's yield and unit boxes */
  const fold = (x) => String(x || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
  // ingredient units as the editor shows them: [stored, es, ja]
  const EDIT_UNITS = [
    ["cup", "taza", "カップ"], ["tbsp", "cda.", "大さじ"], ["tsp", "cdta.", "小さじ"], ["count", "unidad", "個"],
    ["clove", "diente", "かけ"], ["slice", "rebanada", "枚"], ["leaf", "hoja", "枚"], ["pinch", "pizca", "つまみ"],
    ["to taste", "al gusto", "適量"], ["can", "lata", "缶"], ["oz", "oz", "オンス"], ["lb", "lb", "ポンド"],
  ];
  const BACK_YIELD = new Map(), BACK_UNIT = new Map();
  for (const y of YIELDS) [y[2], y[3]].concat(L === 1 ? [y[4]] : []).forEach((w) => BACK_YIELD.set(fold(w), y[0]));
  for (const [en, es, ja] of EDIT_UNITS) {
    [es, es.replace(/\.$/, ""), ja].forEach((w) => BACK_UNIT.set(fold(w), en));
    const u = UNITS.find((x) => x[0].includes(en));
    if (u) [u[1], u[2]].forEach((w) => BACK_UNIT.set(fold(w), en));
  }
  for (const [forms, one, many, ja] of UNITS) [one, many, ja].forEach((w) => { if (!BACK_UNIT.has(fold(w))) BACK_UNIT.set(fold(w), forms[0]); });
  // English: units a recipe has in Spanish or Japanese ("taza", "diente", "al gusto", "大さじ")
  // shown the app's own way ("cup", "clove", "to taste"), plural by the amount
  function enUnit(word, amount) {
    const en = BACK_UNIT.get(fold(word));
    if (!en) return null;
    if (en === "count") return "";
    const u = UNITS.find((x) => x[0][0] === en);
    const many = u && u[0][1] && !INVARIANT.has(en) && amountOf(amount) > 1;
    return many ? u[0][1] : en;
  }
  // the Spanish and Japanese unit words, as written, for finding them in "1 ½ tazas"
  const FOREIGN = [...new Set([...EDIT_UNITS.flatMap((x) => [x[1], x[2]]), ...UNITS.flatMap((x) => [x[1], x[2], x[3]])])]
    .filter((w) => w && !UNIT_MAP.has(w.toLowerCase()));
  const escRe = (w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/ /g, "\\s");
  const FOREIGN_RE = new RegExp(`(^|[\\s\\d½¼¾⅓⅔⅛⅜⅝⅞])(${FOREIGN.sort((x, y) => y.length - x.length).map(escRe).join("|")})(?=$|[\\s,;)]|(?<=\\.))`, "gi");
  const enText = (s) => s.replace(FOREIGN_RE, (all, pre, w, at) => { const t = enUnit(w, s.slice(0, at + pre.length)); return t === null ? all : pre + t; });
  // Japanese counters are shared (枚 is cookie and pizza): keep what the box already says
  // "Makes 4 · porciones": the box shows the plural
  const showYield = (v) => { const y = YIELDS.find((x) => x[0] === v || x[1] === v); return y ? yieldWord(y[1]) : null; };
  const showUnit = (v) => { const u = EDIT_UNITS.find((x) => x[0] === v || (v === "cups" && x[0] === "cup")); return u ? u[1 + L] : null; };
  function editBox(el) {
    if (el.dataset.i18nShown === el.value) return;
    const yieldBox = el.id === "eYield";
    if (!yieldBox && !UNITS_ON) return;
    if (L < 0 && yieldBox) return;
    // in English a unit box shows the app's word for a unit typed in Spanish or Japanese
    const t = L < 0 ? BACK_UNIT.get(fold(el.value)) : yieldBox ? showYield(el.value) : showUnit(el.value);
    if (t && t !== el.value) { el.dataset.i18nStored = el.value; el.value = t; }
    el.dataset.i18nShown = el.value;
  }
  function suggestions(list) {
    if (L < 0 || list.dataset.i18n) return;
    const yields = list.id === "yields";
    if (!yields && !UNITS_ON) return;
    list.dataset.i18n = "1";
    list.querySelectorAll("option").forEach((o) => { const t = yields ? showYield(o.value) : showUnit(o.value); if (t) o.value = t; });
  }
  // what the app reads from the box: the stored word, so amounts still convert and scale
  if (L >= 0) document.addEventListener("input", (e) => {
    const el = e.target;
    if (!el.matches || !el.matches("#eYield, input.unit")) return;
    const yieldBox = el.id === "eYield";
    if (!yieldBox && !UNITS_ON) return;
    const shown = el.value, f = fold(shown);
    const back = yieldBox ? (BACK_YIELD.get(f) ?? (L === 1 && el.dataset.i18nStored && f === fold(showYield(el.dataset.i18nStored)) ? el.dataset.i18nStored : undefined))
      : BACK_UNIT.get(f);
    if (back === undefined) { el.dataset.i18nShown = shown; return; }
    const start = el.selectionStart;
    el.value = back;                       // app.js's own handler runs next and keeps this
    setTimeout(() => { el.value = shown; el.dataset.i18nShown = shown; try { el.setSelectionRange(start, start); } catch { /* */ } });
  }, true);

  /* -------------------------------------------------------- translating */
  const DICT = new Map();
  if (L >= 0) for (const p of PHRASES) DICT.set(p[0], p[1 + L]);
  if (DEBUG) DICT.forEach((v) => made.add(v));
  const norm = (s) => s.replace(/\s+/g, " ").trim();
  function tr(text) {
    const k = norm(text);
    if (!k || L < 0) return text;
    const hit = DICT.get(k);
    if (hit !== undefined) return hit;
    for (const p of PATTERNS) {
      const m = k.match(p[0]);
      if (m) return p[1 + L](m);
    }
    // "4 servings · 10 min · sauce": each part on its own
    if (k.includes(" · ") || /·$/.test(k)) {
      const parts = k.split(/\s*·\s*/);
      const out = parts.map((x) => (x ? tr(x) : x));
      if (out.some((x, i) => x !== parts[i])) return out.join(" · ").trim();
    }
    return text;
  }
  // keep the spaces around a text node as they were (" Save recipe" next to an icon)
  function trNode(text) {
    const k = norm(text);
    if (!k) return text;
    const t = tr(k);
    if (t === k) return text;
    const lead = /^\s/.test(text) ? " " : "", tail = /\s$/.test(text) ? " " : "";
    return lead + t + tail;
  }

  // the cook's own words: never translated
  const MINE = [
    ".nm", ".txt", ".r-title", ".rname", ".notes", ".cook-step .big", ".k-sec", ".cook .t", ".r-title-in", ".r-foot a", ".rcard h3", ".headnote", ".minitag", ".msg", ".tile", ".mh",
    ".chip[data-tag]:not([data-tag=''])", ".tagsin .chip", ".ing-sec", ".step-sec", ".nstep", ".nstep-sec",
    ".note-card div[style*='pre-wrap']", ".r-notes", ".notes-txt", "figcaption",
    "textarea", "input", "code", "pre", "[contenteditable]", ".i18n-keep",
  ].join(",");
  const UNIT_HOME = ".amt, .mv";
  const ATTRS = ["title", "placeholder", "aria-label"];

  function doText(n) {
    const el = n.parentElement;
    if (!el || el.closest("script, style")) return;
    if (el.closest(UNIT_HOME)) { unitsNode(n); return; }
    if (el.closest(MINE)) return;
    const yw = el.closest(".stepper .u") && yieldWord(norm(n.data));
    if (yw) { if (yw !== n.data) n.data = yw; return; }   // "muffins" is the same word in Spanish: writing it again would loop
    // the editor's "Makes 3 · of servings": "of" reads as the yield's label there
    if (norm(n.data) === "of" && el.closest("label.field")) { const w = ["Unidad", "単位"][L]; if (w && n.data !== w) n.data = w; return; }
    const short = el.closest(".side-foot") && SHORT.get(norm(n.data));
    const t = short ? n.data.replace(norm(n.data), short) : trNode(n.data);
    if (t !== n.data) { n.data = t; if (DEBUG) made.add(norm(t)); }
    else if (DEBUG && /[A-Za-z]{2}/.test(t) && !made.has(norm(t))) missing.add(norm(t));
  }
  function unitsNode(n) {
    if (!UNITS_ON) return;
    const amt = n.parentElement.closest(".amt");
    const small = n.parentElement.tagName === "SMALL";
    // a unit alone in <small>: its amount is the text beside it
    const amount = small && amt ? [...amt.childNodes].filter((c) => c.nodeType === 3).map((c) => c.data).join(" ") : undefined;
    const word = norm(n.data).replace(/\s+/g, " ");
    const t = small ? ((L < 0 ? enUnit(word, amount) : unitWord(word, amount)) ?? n.data) : unitsInText(n.data);
    if (t !== n.data) n.data = t;
    // "al gusto" written by hand reaches the page as "0 al gusto": no amount, like "to taste"
    if (small && amt && (BACK_UNIT.get(fold(n.data)) === "to taste" || norm(n.data) === "to taste")) {
      const zero = [...amt.childNodes].find((c) => c.nodeType === 3 && c.data.trim() === "0");
      if (zero) zero.data = "";
    }
    // ja: 大さじ / 小さじ / カップ go before the number: move <small> in front
    if (LANG === "ja" && amt && n.parentElement.tagName === "SMALL" && ["カップ", "大さじ", "小さじ"].includes(n.data.trim())) {
      const small = n.parentElement;
      const num = [...amt.childNodes].find((c) => c.nodeType === 3 && c.data.trim());
      if (num && small.compareDocumentPosition(num) & Node.DOCUMENT_POSITION_PRECEDING) amt.insertBefore(small, num);
    }
  }
  function doAttrs(el) {
    if (el.matches && el.matches("#eYield, input.unit")) editBox(el);
    else if (el.matches && el.matches("datalist#yields, datalist#units")) suggestions(el);
    if (el.closest && el.closest(MINE) && !/^(INPUT|TEXTAREA)$/.test(el.tagName)) return;
    for (const a of ATTRS) {
      const v = el.getAttribute(a);
      if (!v) continue;
      const t = tr(v);
      if (t !== v) { el.setAttribute(a, t); if (DEBUG) made.add(t); }
      else if (DEBUG && /[A-Za-z]{2}/.test(t) && !made.has(t)) missing.add(`[${a}] ${t}`);
    }
  }
  function walk(root) {
    if (root.nodeType === 3) return doText(root);
    if (root.nodeType !== 1) return;
    doAttrs(root);
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    let n;
    while ((n = tw.nextNode())) n.nodeType === 3 ? doText(n) : doAttrs(n);
    if (root.querySelector && root.querySelector("#stAlt") && !root.querySelector("#stLang")) settingsRow(root);
  }

  /* ---------------------------------------------- Settings → Language */
  function settingsRow(root) {
    const after = (root.querySelector("#stUnits") || root.querySelector("#stAlt")).closest(".setrow");
    const row = document.createElement("div");
    row.className = "setrow lang-row";
    row.innerHTML = `<div class="grow"><div class="t">${esc(tr("Language"))}</div>
        <div class="s">${esc(tr("The language of the app. Your recipes stay as you wrote them."))}</div>
        <label class="lang-units"><input type="checkbox" id="stLangUnits" ${UNITS_ON ? "checked" : ""}> <span>${esc(tr("Translate measurement units too (cups, spoons, pinches…)"))}</span></label></div>
      <div class="lang-pick"><select class="in i18n-keep" id="stLang">${LANGS.map(([k, l]) => `<option value="${k}" ${k === LANG ? "selected" : ""}>${l}</option>`).join("")}</select></div>`;
    after.after(row);
    const sel = row.querySelector("#stLang"), box = row.querySelector("#stLangUnits");
    const sync = () => {};
    sel.onchange = sync; box.onchange = sync; sync();
    // applied when Settings closes (Done, ×, Esc), like the dialog's other settings
    const dlg = row.closest("dialog");
    if (dlg) dlg.addEventListener("close", () => {
      if (sel.value === LANG && box.checked === UNITS_ON) return;
      set("cb-lang", sel.value); set("cb-lang-units", box.checked ? "1" : "0"); location.reload();
    }, { once: true });
  }
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  /* ---------------------------------------------------------- start up */
  const css = document.createElement("style");
  css.textContent = `.lang-units{display:flex;gap:8px;align-items:center;margin-top:8px;font-size:13px;color:var(--ink-2);cursor:pointer}
    .lang-units input{width:16px;height:16px;accent-color:var(--accent,currentColor)}
    .lang-units:has(input:disabled){opacity:.5;cursor:default}
    .lang-pick{display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end}
    /* Spanish and Japanese words are longer: keep the bar under the list inside the sidebar */
    html:not([lang=en]) .side-foot{gap:4px;padding-left:8px;padding-right:8px}
    html:not([lang=en]) .side-foot .btn.small{padding-left:9px;padding-right:9px;gap:5px;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    html:not([lang=en]) .side-foot .iconbtn{width:32px;flex-shrink:0}
    @media (min-width:821px) and (max-width:1280px){html:not([lang=en]) .side-foot .btn.small svg{display:none}}`;
  document.head.append(css);

  const start = () => {
    walk(document.body);
    new MutationObserver((muts) => {
      for (const m of muts) {
        if (m.type === "characterData") doText(m.target);
        else if (m.type === "attributes") doAttrs(m.target);
        else m.addedNodes.forEach(walk);
      }
    }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  };
  document.body ? start() : document.addEventListener("DOMContentLoaded", start);
  if (L >= 0) {
    // native boxes and notifications
    for (const f of ["alert", "confirm", "prompt"]) { const o = window[f]; window[f] = (msg, ...a) => o.call(window, msg == null ? msg : tr(String(msg)), ...a); }
    if (window.Notification) {
      const N = window.Notification;
      const T = function (title, opts = {}) { return new N(tr(String(title)), { ...opts, body: opts.body ? tr(String(opts.body)) : opts.body }); };
      Object.setPrototypeOf(T, N); T.prototype = N.prototype;
      Object.defineProperty(T, "permission", { get: () => N.permission });
      T.requestPermission = N.requestPermission.bind(N);
      window.Notification = T;
    }
  }
  window.cookbookI18n = { lang: LANG, units: UNITS_ON, tr, missing };
  if (DEBUG) setInterval(() => { try { navigator.sendBeacon("/__i18n-missing", JSON.stringify([...missing])); } catch { /* */ } }, 1500);
})();
