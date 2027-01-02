# Inventario de equivalencia

Qué pasa en INFSP6 con cada función de la biblioteca inglesa 6.12.8. Lo comprueba
`python3 Pruebas/probar.py inventario`, que falla si alguna función no tiene estado. El
formato está en [LEEME.md](LEEME.md), en «Inventario de equivalencia».

Donde pone «X» hace lo mismo que «Y», las dos órdenes se compararon una vez, al escribir
la tabla, en Z5, Z8 y Glulx. Mientras no cite una prueba, la batería no lo vigila.

Se comparan los efectos, no los textos: un error de lengua no impide que una función sea
equivalente. Esos errores están marcados en `mensajes/mensajes.textos`. Los textos fijos
en segunda persona cuentan una sola vez, en `narrative_voice`.

## PR previstos

Son los números del plan de trabajo, no los de GitHub. Cada función pendiente dice cuál
la resuelve.

- PR 3: lengua y concordancia de los mensajes
- PR 4: voz del protagonista
- PR 5: lectura de lo que se escribe
- PR 6: pronombres, infinitivos y dialecto
- PR 7: lo que recibe el juego
- PR 8: personalización por el autor
- PR 9: varios objetos y «todo»
- PR 10: patrones y preposiciones
- PR 11: listas, grabación y depuración
- PR 12: «pide a Ana que abra la puerta»
- PR 13: pregunta «¿Cuál concretamente…?» y desempate
- PR 14: resto de sustituciones

## Acciones y patrones

| Función | Estado | Prueba o motivo |
|---|---|---|
| `LMode1: brief` | equivalente | `regresiones: modos_de_descripcion` |
| `LMode2: verbose` | equivalente | `regresiones: modos_de_descripcion` |
| `LMode3: superbrief` | equivalente | `regresiones: modos_de_descripcion` |
| `LModeNormal: normal` | equivalente | «normal» hace lo mismo que «normal» |
| `NotifyOn: notify` | pendiente (PR 10) | «notificar», sin más, no se entiende |
| `NotifyOn: notify 'on'` | equivalente | «notificar si» hace lo mismo que «notify on» |
| `NotifyOff: notify 'off'` | equivalente | «notificar no» hace lo mismo que «notify off» |
| `Pronouns: pronouns` | equivalente | «pronombres» hace lo mismo que «pronouns» |
| `Quit: quit` | equivalente | `diferencial: abandonar y arrepentirse` |
| `CommandsOn: recording` | pendiente (PR 11) | «grabacion» solo existe con `DEBUG`; en inglés, siempre |
| `CommandsOn: recording 'on'` | pendiente (PR 11) | «grabacion» solo existe con `DEBUG`; en inglés, siempre |
| `CommandsOff: recording 'off'` | pendiente (PR 11) | «grabacion» solo existe con `DEBUG`; en inglés, siempre |
| `CommandsRead: replay` | pendiente (PR 11) | «replay» solo existe con `DEBUG`; en inglés, siempre |
| `Restart: restart` | equivalente | leído en la gramática: «reiniciar» |
| `Restore: restore` | equivalente | `diferencial: guardar y cargar` |
| `Save: save` | equivalente | `diferencial: guardar y cargar` |
| `Score: score` | equivalente | «puntuacion» hace lo mismo que «score» |
| `FullScore: fullscore` | equivalente | «total» hace lo mismo que «fullscore» |
| `FullScore: fullscore 'score'` | equivalente | «puntuacion total» hace lo mismo que «full score» |
| `ScriptOn: script` | equivalente | `regresiones: transcripcion` |
| `ScriptOn: script 'on'` | equivalente | leído en la gramática: «transcripcion si» |
| `ScriptOff: script 'off'` | equivalente | «transcripcion no» hace lo mismo que «script off» |
| `ScriptOff: noscript` | equivalente | «notranscripcion» hace lo mismo que «noscript» |
| `Verify: verify` | equivalente | «verificar» hace lo mismo que «verify» |
| `Version: version` | equivalente | «version» hace lo mismo que «version» |
| `Objects: objects` | equivalente | «objetos» hace lo mismo que «objects» |
| `ObjectsTall: objects 'tall'` | pendiente (PR 11) | falta la acción: «objetos» no admite formato |
| `ObjectsWide: objects 'wide'` | pendiente (PR 11) | falta la acción: «objetos» no admite formato |
| `Places: places` | equivalente | «lugares» hace lo mismo que «places» |
| `PlacesTall: places 'tall'` | pendiente (PR 11) | falta la acción: «lugares» no admite formato |
| `PlacesWide: places 'wide'` | pendiente (PR 11) | falta la acción: «lugares» no admite formato |
| `ActionsOn: actions` | equivalente | «acciones» hace lo mismo que «actions» |
| `ActionsOn: actions 'on'` | equivalente | «acciones si» hace lo mismo que «actions on» |
| `ActionsOff: actions 'off'` | equivalente | «acciones no» hace lo mismo que «actions off» |
| `ChangesOn: changes` | equivalente | «cambios» hace lo mismo que «changes» |
| `ChangesOn: changes 'on'` | equivalente | «cambios si» hace lo mismo que «changes on» |
| `ChangesOff: changes 'off'` | equivalente | «cambios no» hace lo mismo que «changes off» |
| `GoNear: gonear anynumber` | pendiente (PR 11) | «gonear 30» no se entiende: no admite el número de un objeto |
| `GoNear: gonear noun` | pendiente (PR 11) | «irdonde», «xmueve», «xroba», «xarbol» y «xobjeto» ven todo el juego, pero «gonear», «abstract», «purloin», «tree» y «showobj» solo lo que está al alcance |
| `Goto: goto anynumber` | pendiente (PR 11) | usa `number`, que no admite más de cuatro cifras; en Glulx los números de objeto las superan |
| `Predictable: random` | equivalente | «aleatorio» hace lo mismo que «random» |
| `RoutinesOn: routines` | equivalente | leído en la gramática: «rutinas» |
| `RoutinesOn: routines 'on'` | equivalente | leído en la gramática: «rutinas si» |
| `RoutinesVerbose: routines 'verbose'` | pendiente (PR 11) | falta la acción: «rutinas verbose» no se entiende |
| `RoutinesOff: routines 'off'` | equivalente | «rutinas no» hace lo mismo que «routines off» |
| `Scope: scope` | equivalente | «alcance» hace lo mismo que «scope» |
| `Scope: scope anynumber` | pendiente (PR 11) | «alcance 30» no se entiende: no admite el número de un objeto |
| `Scope: scope noun` | equivalente | «alcance ana» hace lo mismo que «scope ann» |
| `ShowDict: showdict` | equivalente | «xdiccionario» hace lo mismo que «showdict» |
| `ShowDict: showdict topic` | equivalente | «xdiccionario llave» hace lo mismo que «showdict key» |
| `ShowObj: showobj` | equivalente | «xobjeto» hace lo mismo que «showobj» |
| `ShowObj: showobj anynumber` | pendiente (PR 11) | usa `number`, que no admite más de cuatro cifras; en Glulx los números de objeto las superan |
| `ShowObj: showobj multi` | pendiente (PR 11) | «irdonde», «xmueve», «xroba», «xarbol» y «xobjeto» ven todo el juego, pero «gonear», «abstract», «purloin», «tree» y «showobj» solo lo que está al alcance |
| `ShowVerb: showverb special` | pendiente (PR 11) | «xverbo coge» funciona; falta «showverb» |
| `TimersOn: timers` | equivalente | «temporizadores» hace lo mismo que «timers» |
| `TimersOn: timers 'on'` | equivalente | «temporizadores si» hace lo mismo que «timers on» |
| `TimersOff: timers 'off'` | equivalente | «temporizadores no» hace lo mismo que «timers off» |
| `TraceOn: trace` | equivalente | «traza» hace lo mismo que «trace» |
| `TraceLevel: trace number` | equivalente | «traza 1» hace lo mismo que «trace 1» |
| `TraceOn: trace 'on'` | equivalente | «traza si» hace lo mismo que «trace on» |
| `TraceOff: trace 'off'` | equivalente | «traza no» hace lo mismo que «trace off» |
| `XAbstract: abstract anynumber 'to' anynumber` | pendiente (PR 11) | «abstract 30 a 31» no se entiende: no admite el número de un objeto |
| `XAbstract: abstract noun 'to' noun` | pendiente (PR 11) | «irdonde», «xmueve», «xroba», «xarbol» y «xobjeto» ven todo el juego, pero «gonear», «abstract», «purloin», «tree» y «showobj» solo lo que está al alcance |
| `XPurloin: purloin anynumber` | pendiente (PR 11) | «xroba 30» no se entiende: no admite el número de un objeto |
| `XPurloin: purloin multi` | pendiente (PR 11) | «irdonde», «xmueve», «xroba», «xarbol» y «xobjeto» ven todo el juego, pero «gonear», «abstract», «purloin», «tree» y «showobj» solo lo que está al alcance |
| `XTree: tree` | equivalente | «xarbol» hace lo mismo que «tree» |
| `XTree: tree anynumber` | pendiente (PR 11) | «xarbol 30» no se entiende: no admite el número de un objeto |
| `XTree: tree noun` | pendiente (PR 11) | «irdonde», «xmueve», «xroba», «xarbol» y «xobjeto» ven todo el juego, pero «gonear», «abstract», «purloin», «tree» y «showobj» solo lo que está al alcance |
| `Glklist: glklist` | equivalente | «glklist» hace lo mismo que «glklist» |
| `Answer: answer topic 'to' creature` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `second` es `'la'` |
| `Ask: ask creature 'about' topic` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `second` es `'la'` |
| `AskFor: ask creature 'for' noun` | equivalente | «pide la llave a ana» hace lo mismo que «ask ann for key» |
| `AskTo: ask/tell creature 'to' topic` | pendiente (PR 12) | falta la acción: «pide a ana que coja la llave» no se entiende. Sí «ana, coge la llave» |
| `AskTo: ask 'that' creature topic` | pendiente (PR 12) | falta la acción: «pide a ana que coja la llave» no se entiende. Sí «ana, coge la llave» |
| `Attack: attack noun` | equivalente | «rompe la caja» hace lo mismo que «attack box» |
| `Blow: blow held` | equivalente | «sopla la llave». Si no se lleva, el inglés la coge antes y el español sopla sin cogerla, como pide «sopla la vela» |
| `Mild: bother` | equivalente | «tonto» hace lo mismo que «bother» |
| `Mild: bother topic` | equivalente | «tonto caja» hace lo mismo que «bother box» |
| `Burn: burn noun` | equivalente | «quema la caja» hace lo mismo que «burn box» |
| `Burn: burn noun 'with' held` | pendiente (PR 10) | «quema la caja con la llave» funciona; «enciende la caja con la llave» no se entiende. Con un objeto `switchable` será una adaptación: «quema X con Y» |
| `Buy: buy noun` | equivalente | «compra la llave» hace lo mismo que «buy key» |
| `Take: carry/get/hold/take multi` | equivalente | `diferencial: coger, meter y sacar`. Con «todo», el orden de los objetos es otro |
| `Remove: carry/get/hold/take multiinside 'from'/'off' noun` | equivalente | `diferencial: coger, meter y sacar` |
| `Inv: carry/hold/take 'inventory'` | equivalente | «inventario» hace lo mismo que «take inventory» |
| `Climb: climb noun` | equivalente | «escala la mesa» hace lo mismo que «climb table» |
| `Climb: climb 'up'/'over' noun` | equivalente | «trepa por la mesa» hace lo mismo que «climb up table» |
| `Close: close noun` | equivalente | `diferencial: cerradura` |
| `Close: close 'up' noun` | equivalente | «cierra la caja» hace lo mismo que «close up box» |
| `SwitchOff: close/switch/turn 'off' noun` | equivalente | `diferencial: esperar y mirar` |
| `Consult: consult noun 'about' topic` | equivalente | «consulta la caja sobre moneda» hace lo mismo que «consult box about coin» |
| `Consult: consult noun 'on' topic` | equivalente | «consulta la caja acerca de moneda» hace lo mismo que «consult box on coin» |
| `Cut: cut noun` | equivalente | «corta la caja» hace lo mismo que «cut box» |
| `Dig: dig noun` | equivalente | «cava la caja» hace lo mismo que «dig box» |
| `Dig: dig noun 'with' held` | equivalente | «cava la caja con la llave» hace lo mismo que «dig box with key» |
| `Dig: dig 'in' noun` | equivalente | «cava en la caja» hace lo mismo que «dig in box» |
| `Dig: dig 'in' noun 'with' held` | equivalente | «cava en la caja con la llave» hace lo mismo que «dig in box with key» |
| `Disrobe: disrobe multi` | pendiente (PR 9) | «quítate el sombrero y el abrigo» no admite varios objetos |
| `Drink: drink noun` | equivalente | «bebe la caja» hace lo mismo que «drink box» |
| `Drop: drop multiheld` | equivalente | `diferencial: coger, meter y sacar` |
| `Insert: drop multiexcept 'in'/'into'/'down' noun` | equivalente | «deja el sombrero y el abrigo en la caja» hace lo mismo que «drop hat and coat in box» |
| `PutOn: drop/put multiexcept 'on'/'onto' noun` | equivalente | «pon el sombrero y el abrigo sobre la mesa» hace lo mismo que «put hat and coat on table» |
| `Eat: eat held` | equivalente | «come la llave» hace lo mismo que «eat key» |
| `Empty: empty noun` | equivalente | «vacía la caja» hace lo mismo que «empty box» |
| `Empty: empty 'out' noun` | equivalente | «vacía la caja» hace lo mismo que «empty out box» |
| `Empty: empty noun 'out'` | equivalente | «vacía la caja» hace lo mismo que «empty box out» |
| `EmptyT: empty noun 'to'/'into'/'on'/'onto' noun` | equivalente | «vacía la caja en la mesa» hace lo mismo que «empty box on table» |
| `GoIn: enter/in` | equivalente | «entra» hace lo mismo que «enter» |
| `Enter: enter/go noun` | equivalente | «sube a la mesa» hace lo mismo que «enter table» |
| `Examine: examine/read noun` | equivalente | `diferencial: esperar y mirar` |
| `Exit: exit/stand` | equivalente | «sal» hace lo mismo que «exit» |
| `Exit: exit/leave noun` | equivalente | «sal de la mesa» hace lo mismo que «leave table», aunque pasa antes por `GetOff` |
| `Fill: fill noun` | equivalente | «llena la caja» hace lo mismo que «fill box» |
| `Fill: fill noun 'from' noun` | pendiente (PR 10) | «llena la caja en el armario» no se entiende |
| `Exit: get 'out'/'off'/'up' 'of'/'from' noun` | equivalente | «sal de la mesa» hace lo mismo que «get out of table», aunque pasa antes por `GetOff` |
| `Enter: get 'in'/'into'/'on'/'onto' noun` | equivalente | «súbete a la mesa» hace lo mismo que «get on table» |
| `GetOff: get 'off' noun` | equivalente | «baja de la mesa» hace lo mismo que «get off table» |
| `Give: give creature held reverse` | equivalente | «da a ana la llave» hace lo mismo que «give ann key» |
| `Give: give held 'to' creature` | equivalente | «da la llave a ana» hace lo mismo que «give key to ann» |
| `Give: give 'over' held 'to' creature` | equivalente | «da la llave a ana» hace lo mismo que «give over key to ann» |
| `VagueGo: go/leave` | equivalente | «ve» hace lo mismo que «go» |
| `Go: go/leave noun=ADirection` | equivalente | `diferencial: subir sin más` |
| `Exit: go 'out'/'outside'` | pendiente (PR 10) | «ve fuera» sale del soporte, pero como `Go`; en inglés es `Exit` |
| `GoIn: go 'in'/'inside'` | equivalente | «entra» hace lo mismo que «go in» |
| `Enter: go/leave 'into'/'in'/'inside'/'through' noun` | equivalente | «entra en la mesa» hace lo mismo que «go in table» |
| `Insert: insert multiexcept 'in'/'into' noun` | equivalente | «mete el sombrero y el abrigo en la caja» hace lo mismo que «insert hat and coat in box» |
| `Inv: inventory` | equivalente | «inventario» hace lo mismo que «inventory» |
| `InvTall: inventory 'tall'` | equivalente | «inventario breve» hace lo mismo que «inventory tall» |
| `InvWide: inventory 'wide'` | equivalente | «inventario ancho» hace lo mismo que «inventory wide» |
| `Jump: jump` | equivalente | «salta» hace lo mismo que «jump» |
| `JumpIn: jump 'in' noun` | equivalente | «salta en la caja» hace lo mismo que «jump in box» |
| `JumpIn: jump 'into' noun` | equivalente | «salta dentro de la caja» hace lo mismo que «jump into box» |
| `JumpOn: jump 'on' noun` | pendiente (PR 10) | «salta arriba de la mesa» funciona; «salta encima de la mesa» no se entiende |
| `JumpOn: jump 'upon' noun` | equivalente | «salta arriba de la mesa» hace lo mismo que «jump upon table» |
| `JumpOver: jump 'over' noun` | equivalente | «salta por encima de la mesa» hace lo mismo que «jump over table» |
| `Kiss: kiss creature` | equivalente | «besa a ana» hace lo mismo que «kiss ann» |
| `Listen: listen` | equivalente | «escucha» hace lo mismo que «listen» |
| `Listen: listen noun` | equivalente | «escucha la caja» hace lo mismo que «listen box» |
| `Listen: listen 'to' noun` | equivalente | «escucha a ana» hace lo mismo que «listen to ann» |
| `Lock: lock noun 'with' held` | equivalente | `diferencial: cerradura` |
| `Look: look` | equivalente | `diferencial: esperar y mirar` |
| `Examine: look 'at' noun` | equivalente | «mira la caja» hace lo mismo que «look at box» |
| `Search: look 'inside'/'in'/'into'/'through'/'on' noun` | equivalente | «mira en la caja» hace lo mismo que «look in box» |
| `LookUnder: look 'under' noun` | equivalente | «mira debajo de la mesa» hace lo mismo que «look under table» |
| `Consult: look 'up' topic 'in' noun` | equivalente | «busca moneda en la caja» hace lo mismo que «look up coin in box» |
| `Examine: look noun=ADirection` | equivalente | «mira norte» hace lo mismo que «look north» |
| `Examine: look 'to' noun=ADirection` | equivalente | «mira al norte» hace lo mismo que «look to north» |
| `No: no` | equivalente | «nx» hace lo mismo que «no» |
| `Open: open noun` | equivalente | `diferencial: cerradura` |
| `Unlock: open/pry/unlock noun 'with' held` | equivalente | `diferencial: cerradura` |
| `Take: peel noun` | equivalente | «coge la llave» hace lo mismo que «peel key» |
| `Take: peel 'off' noun` | equivalente | «coge la llave» hace lo mismo que «peel off key» |
| `Take: pick 'up' multi` | equivalente | «coge la llave y la moneda» hace lo mismo que «pick up key and coin» |
| `Take: pick multi 'up'` | equivalente | «coge la llave y la moneda» hace lo mismo que «pick key and coin up» |
| `Pray: pray` | equivalente | «reza» hace lo mismo que «pray» |
| `Unlock: pry 'apart'/'open' noun 'with' held` | equivalente | «palanca abre el armario con la llave» hace lo mismo que «pry open wardrobe with key» |
| `Unlock: pry noun 'apart'/'open' 'with' held` | equivalente | «palanca el armario abre con la llave» hace lo mismo que «pry wardrobe open with key» |
| `Pull: pull noun` | equivalente | «tira de la caja» hace lo mismo que «pull box» |
| `Push: push noun` | equivalente | «empuja la caja» hace lo mismo que «push box» |
| `PushDir: push noun noun` | pendiente (PR 7) | «empuja la caja al norte» coge la caja, como `Transfer`. «Empuja la caja hacia el norte» funciona |
| `Transfer: push noun 'to' noun` | equivalente | «mueve la llave a la caja» hace lo mismo que «push key to box» |
| `Insert: put multiexcept 'in'/'inside'/'into' noun` | equivalente | `diferencial: coger, meter y sacar` |
| `Wear: put 'on' multiheld` | pendiente (PR 9) | «ponte» no admite varios objetos: `diferencial: ponerse varias prendas` |
| `Drop: put 'down' multiheld` | equivalente | «deja el sombrero y el abrigo» hace lo mismo que «put down hat and coat» |
| `Drop: put multiheld 'down'` | equivalente | «deja el sombrero y el abrigo» hace lo mismo que «put hat and coat down» |
| `Consult: read 'about' topic 'in' noun` | equivalente | «lee sobre moneda en la caja» hace lo mismo que «read about coin in box» |
| `Consult: read topic 'in' noun` | equivalente | «lee moneda en la caja» hace lo mismo que «read coin in box» |
| `Disrobe: remove worn` | pendiente (PR 7) | si se ordena a un personaje, lo hace el protagonista: `diferencial: orden a un personaje: quitar con «quita»` |
| `Remove: remove multi` | pendiente (PR 9) | «quita la moneda» y «quita la moneda de la caja» funcionan, pero no con varios objetos ni con «todo» |
| `Remove: remove multiinside 'from' noun` | pendiente (PR 9) | «quita la moneda» y «quita la moneda de la caja» funcionan, pero no con varios objetos ni con «todo» |
| `Rub: rub noun` | equivalente | «limpia la caja» hace lo mismo que «rub box» |
| `Search: search noun` | equivalente | «registra la caja» hace lo mismo que «search box» |
| `Set: set noun` | equivalente | «ajusta la lámpara» hace lo mismo que «set lamp» |
| `SetTo: set noun 'to' special` | pendiente (PR 7) | «ajusta la lámpara a 5» deja `second` a 0 |
| `Strong: shit` | equivalente | «mierda» hace lo mismo que «shit» |
| `Strong: shit topic` | equivalente | «mierda caja» hace lo mismo que «shit box» |
| `Show: show creature held reverse` | equivalente | «muestra a ana la llave» hace lo mismo que «show ann key» |
| `Show: show held 'to' creature` | equivalente | «muestra la llave a ana» hace lo mismo que «show key to ann» |
| `Sing: sing` | equivalente | «canta» hace lo mismo que «sing» |
| `Enter: sit 'on' 'top' 'of' noun` | pendiente (PR 10) | «siéntate encima de la mesa» no se entiende; «siéntate en la mesa», sí |
| `Enter: sit 'on'/'in'/'inside' noun` | equivalente | «siéntate en la mesa» hace lo mismo que «sit on table» |
| `Sleep: sleep` | equivalente | «duerme» hace lo mismo que «sleep» |
| `Smell: smell` | equivalente | «huele» hace lo mismo que «smell» |
| `Smell: smell noun` | equivalente | «huele la caja» hace lo mismo que «smell box» |
| `Sorry: sorry` | equivalente | «perdon» hace lo mismo que «sorry» |
| `Squeeze: squeeze noun` | equivalente | «aprieta la caja» hace lo mismo que «squeeze box» |
| `Exit: stand 'up'` | equivalente | «levántate» hace lo mismo que «stand up» |
| `Enter: stand 'on' noun` | adaptación | «sube a la mesa» |
| `Swim: swim` | equivalente | «nada» hace lo mismo que «swim» |
| `Swing: swing noun` | equivalente | «balancéate en la mesa» hace lo mismo que «swing table» |
| `Swing: swing 'on' noun` | equivalente | «balancéate en la mesa» hace lo mismo que «swing on table» |
| `SwitchOn: switch noun` | equivalente | «enciende la lámpara» hace lo mismo que «switch lamp» |
| `SwitchOn: switch/turn noun 'on'` | equivalente | «enciende la lámpara» hace lo mismo que «switch lamp on» |
| `SwitchOff: switch/turn noun 'off'` | equivalente | «apaga la lámpara» hace lo mismo que «switch lamp off» |
| `SwitchOn: switch/turn 'on' noun` | equivalente | `diferencial: esperar y mirar` |
| `Disrobe: take 'off' multiheld` | pendiente (PR 9) | «quítate el sombrero y el abrigo» no admite varios objetos |
| `Taste: taste noun` | equivalente | «prueba la caja» hace lo mismo que «taste box» |
| `Tell: tell creature 'about' topic` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `second` es `'la'` |
| `Think: think` | equivalente | «piensa» hace lo mismo que «think» |
| `ThrowAt: throw noun` | adaptación | «lanza la llave» pregunta a dónde, en lugar de responder que no serviría de nada |
| `ThrowAt: throw held 'at'/'against'/'on'/'onto' noun` | pendiente (PR 10) | «lanza la llave contra la caja» funciona; «lanza la llave sobre la mesa» no se entiende |
| `Tie: tie noun` | equivalente | «ata la caja» hace lo mismo que «tie box» |
| `Tie: tie noun 'to' noun` | equivalente | «ata la caja a la mesa» hace lo mismo que «tie box to table» |
| `Touch: touch noun` | equivalente | «toca la caja» hace lo mismo que «touch box» |
| `Transfer: transfer noun 'to' noun=NotPlayer` | equivalente | «transfiere la llave a la caja» hace lo mismo que «transfer key to box» |
| `Take: transfer noun 'to' noun=IsPlayer` | pendiente (PR 7) | «transfiere la llave a mí» no se entiende |
| `Turn: turn noun` | equivalente | «gira la caja» hace lo mismo que «turn box» |
| `Wait: wait` | equivalente | `diferencial: esperar y mirar` |
| `Wake: wake` | equivalente | «despierta» hace lo mismo que «wake» |
| `Wake: wake 'up'` | equivalente | «despierta» hace lo mismo que «wake up» |
| `WakeOther: wake creature` | equivalente | «despierta a ana» hace lo mismo que «wake ann» |
| `WakeOther: wake creature 'up'` | equivalente | «despierta a ana» hace lo mismo que «wake ann up» |
| `WakeOther: wake 'up' creature` | equivalente | «despierta a ana» hace lo mismo que «wake up ann» |
| `WaveHands: wave` | equivalente | «gesticula» hace lo mismo que «wave» |
| `Wave: wave noun` | equivalente | «agita la llave» hace lo mismo que «wave key» |
| `Wave: wave noun 'at' noun` | pendiente (PR 10) | «agita la llave a ana» no se entiende |
| `WaveHands: wave 'at' noun` | pendiente (PR 10) | «saluda a ana» no se entiende |
| `Wear: wear multiheld` | pendiente (PR 9) | «ponte» no admite varios objetos: `diferencial: ponerse varias prendas` |
| `Yes: yes` | equivalente | «si» hace lo mismo que «yes» |

## Mensajes

| Función | Estado | Prueba o motivo |
|---|---|---|
| `Answer 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Ask 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Attack 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Burn 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Buy 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Climb 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Close 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `CommandsOff 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `CommandsOn 1`, `CommandsOn 3-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `CommandsRead 2-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Consult 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Cut 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Dig 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Disrobe 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Drink 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Drop 1`, `Drop 3-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Eat 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `EmptyT 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Enter 1`, `Enter 3-7` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Examine 1-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Exit 1-6` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Fill 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `FullScore 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `GetOff 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Give 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Go 1-7` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Insert 1-3`, `Insert 5`, `Insert 7-9` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Inv 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Jump 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `JumpIn 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `JumpOn 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `JumpOver 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Kiss 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `LMode1 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `LMode2 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `LMode3 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `ListMiscellany 1-22` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Listen 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Lock 1-5` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Look 1-7` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `LookUnder 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Mild 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Miscellany 1-4`, `Miscellany 6-11`, `Miscellany 13-17`, `Miscellany 19-59` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `No 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `NotifyOff 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `NotifyOn 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Objects 2-10` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Open 1-6` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Order 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Places 2-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Pray 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Prompt 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Pronouns 1-5` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Pull 1-6` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Push 1-5` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `PushDir 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `PutOn 1-4`, `PutOn 6-8` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Quit 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Remove 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Restart 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Restore 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Rub 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Save 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Score 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `ScriptOff 1-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `ScriptOn 1-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Search 1-7` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Set 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `SetTo 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Show 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Sleep 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Smell 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Sorry 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Squeeze 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Strong 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Swim 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Swing 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `SwitchOff 1-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `SwitchOn 1-3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Take 1-13` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Taste 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Tell 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Think 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `ThrowAt 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Tie 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Touch 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Turn 1-5` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Unlock 1-4` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `VagueGo 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Verify 1-2` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Wait 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Wake 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `WakeOther 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Wave 1`, `Wave 3` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `WaveHands 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Wear 1-5` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `Yes 1` | equivalente | dice lo mismo que el inglés, cotejado por lectura |
| `RunTimeError` | pendiente (PR 3) | falta: el error de ejecución sale sin explicación |
| `Transfer 1` | pendiente (PR 3) | dice que el objeto ya se tiene; el inglés, que se sigue teniendo tras fallar el intento |
| `CommandsOn 2` | pendiente (PR 3) | parece un éxito, y es que no se puede grabar mientras se reproducen órdenes |
| `CommandsRead 1`, `CommandsRead 5` | pendiente (PR 3) | habla de «acciones», y son las órdenes grabadas |
| `Touch 3` | pendiente (PR 3) | en primera persona no se entiende como rechazo |
| `Blow 1`, `Enter 2`, `PushDir 3`, `Sing 1` | pendiente (PR 3) | con otro personaje, no dice quién actúa |
| `Miscellany 5` | pendiente (PR 5) | ofrece ANULAR aunque el intérprete no lo admita |
| `Fill 2`, `Wave 2`, `WaveHands 2` | pendiente (PR 10) | no nombra el segundo objeto o a la persona |
| `Objects 1`, `Places 1` | pendiente (PR 11) | la cabecera no vale para el formato vertical |
| `Miscellany 60` | adaptación | solo lo llama la API inglesa de textos, que INFSP6 sustituye por sus rutinas |
| `Burn 2`, `Climb 2`, `Cut 2` | equivalente | rechaza la acción con el mismo texto que el mensaje 1; el inglés usa otro con seres animados |

## Puntos de extensión

| Función | Estado | Prueba o motivo |
|---|---|---|
| `LanguageCases`, `LanguageCommand`, `LanguageRefers`, `LanguageInitialise`, `LanguageBanner`, `LanguageVersionSub`, `LanguageError` | equivalente | INFSP6 no lo usa: queda como en inglés |
| `LanguageToInformese`, `LanguageIsVerb`, `LanguagePrintShortName`, `LanguageVersion` | equivalente | lo define INFSP6 para el español |
| `MoveCursor`, `DrawStatusLine`, `task_scores`, `LibraryMessages`, `TaskScore`, `Story`, `Headline`, `PrintRank`, `AfterLife`, `AfterPrompt`, `Amusing`, `BeforeParsing`, `DarkToDark`, `DeathMessage`, `Epilogue`, `GamePostRoutine`, `GamePreRoutine`, `InScope`, `LookRoutine`, `NewRoom`, `ObjectDoesNotFit`, `ParseNumber`, `ParserError`, `PrintTaskName`, `TimePasses`, `UnknownVerb`, `AfterSave`, `AfterRestore`, `HandleGlkEvent`, `IdentifyGlkObject`, `InitGlkWindow`, `ext_handleglkevent`, `ext_afterprompt`, `ext_beforeparsing`, `ext_unknownverb`, `ext_parsererror`, `ext_inscope`, `ext_parsenumber`, `ext_afterlife`, `ext_timepasses`, `ext_initialise`, `ext_deathmessage`, `ext_amusing`, `ext_gamepreroutine`, `ext_gamepostroutine`, `ext_initglkwindow`, `ext_identifyglkobject`, `ext_messages`, `ext_darktodark`, `ext_lookroutine`, `ext_newroom`, `ext_objectdoesnotfit`, `ext_printrank`, `ext_printtaskname`, `ext_aftersave`, `ext_afterrestore` | equivalente | heredado: lo llama una rutina del núcleo que INFSP6 no sustituye |
| `d_obj`, `u_obj` | pendiente (PR 7) | con `WITHOUT_DIRECTIONS`, «sube» y «baja» dan un error de ejecución |
| `ParseNoun` | equivalente | el juego puede definir la suya, que sustituye a la española |
| `ChooseObjects` | pendiente (PR 8) | la biblioteca define la suya: la del juego no compila sin `Replace` |
| `PrintVerb` | equivalente | la llama la `LanguageVerb` española si el verbo no es irregular |
| `ext_chooseobjects` | pendiente (PR 8) | no se ejecuta si el objeto se nombra por su sustantivo |
| `ext_printverb` | pendiente (PR 8) | no se ejecuta nunca: la `LanguageVerb` española siempre responde |
| `ext_parsenoun` | pendiente (PR 8) | no se ejecuta nunca: la `ParseNoun` española siempre responde |

## Opciones de compilación

| Función | Estado | Prueba o motivo |
|---|---|---|
| `COMMENT_CHARACTER`, `DEBUG`, `NO_PLACES`, `COLOR`, `COLOUR`, `START_MOVE`, `MAX_TIMERS`, `OOPS_CHECK`, `NO_TAKE_ALL`, `TRADITIONAL_TAKE_ALL`, `NOINITIAL_LOOK`, `NO_SCORE`, `SHORTNAMEBUF_LEN`, `NITFOL_HOOKS`, `AMUSING_PROVIDED`, `MAX_CARRIED`, `MAX_SCORE`, `NUMBER_TASKS`, `OBJECT_SCORE`, `ROOM_SCORE`, `SACK_OBJECT`, `TASKS_PROVIDED`, `STRICT_MODE`, `MANUAL_PRONOUNS` | equivalente | heredado: la leen rutinas del núcleo que INFSP6 no sustituye |
| `INFIX` | equivalente | heredado: compila, sin probar en una partida |
| `SERIAL_COMMAS` | adaptación | en español no se escribe esa coma |
| `WITHOUT_DIRECTIONS` | pendiente (PR 7) | «sube» y «baja» dan un error de ejecución |
| `DIALECT_US` | adaptación | es propia del inglés; INFSP6 tiene `dialecto_sudamericano` |
| `DEATH_MENTION_UNDO` | pendiente (PR 5) | ofrece ANULAR aunque el intérprete no lo admita |

## Propiedades y atributos

| Función | Estado | Prueba o motivo |
|---|---|---|
| `animate`, `absent`, `clothing`, `concealed`, `container`, `door`, `edible`, `enterable`, `general`, `light`, `lockable`, `locked`, `moved`, `on`, `open`, `openable`, `proper`, `scenery`, `scored`, `static`, `supporter`, `switchable`, `talkable`, `transparent`, `visited`, `workflag`, `worn`, `male`, `female`, `neuter`, `pluralname`, `infix__watching`, `before`, `after`, `life`, `n_to`, `s_to`, `e_to`, `w_to`, `ne_to`, `nw_to`, `se_to`, `sw_to`, `u_to`, `d_to`, `in_to`, `out_to`, `door_to`, `with_key`, `door_dir`, `invent`, `plural`, `add_to_scope`, `list_together`, `react_before`, `react_after`, `grammar`, `initial`, `when_open`, `when_closed`, `when_on`, `when_off`, `description`, `describe`, `article`, `found_in`, `time_left`, `number`, `time_out`, `daemon`, `each_turn`, `capacity`, `short_name_indef`, `parse_name`, `inside_description`, `name`, `nameless`, `posture`, `before_implicit` | equivalente | heredado del núcleo |
| `orders` | pendiente (PR 7) | «ana, sube» y «ana, quita el sombrero» las ejecuta el protagonista: `diferencial: orden a un personaje: subir`, `diferencial: orden a un personaje: quitar con «quita»` |
| `cant_go` | pendiente (PR 4) | «No puedes ir por ahí» no cambia con la persona |
| `short_name` | pendiente (PR 4) | el protagonista pierde su nombre propio al asignar la persona |
| `articles` | limitación conocida | INFSP6 añade el espacio que en inglés incluye cada texto. Cambiarlo dejaría sin espacio a los juegos españoles |
| `narrative_voice` | pendiente (PR 4) | hay textos fijos en segunda persona del singular |
| `narrative_tense` | limitación conocida | no se admite la narración en pasado: los textos de la biblioteca están en presente. Se ha aplazado |

## Rutinas de idioma

| Función | Estado | Prueba o motivo |
|---|---|---|
| `LanguageToInformese` | pendiente (PR 6) | los verbos de nueve letras o más pierden el pronombre: «despiértala» ejecuta `Wake`, no `WakeOther` |
| `LanguageContraction`, `LanguageDirection`, `LanguageNumber`, `LanguageTimeOfDay`, `LanguageVerb`, `LanguageVerbLikesAdverb`, `ThatOrThose`, `Tense`, `LowerCase`, `UpperCase`, `LanguageLM` | equivalente | INFSP6 tiene la suya para el español |
| `LanguageVerbIsDebugging` | pendiente (PR 11) | no reconoce «gonear», «abstract», «purloin», «tree» ni «showobj» |
| `LanguageVerbMayBeName` | pendiente (PR 5) | al responder a «¿Cuál concretamente…?», «corta» se toma por el verbo |
| `ItOrThem`, `CThatOrThose`, `CTheyreOrThats`, `IsOrAre`, `nop`, `SubjectNotPlayer`, `CSubjectVoice`, `CSubjectVerb`, `CSubjectIs`, `CSubjectIsnt`, `CSubjectHas`, `CSubjectWill`, `CSubjectCan`, `CSubjectCant`, `CSubjectDont`, `OnesSelf`, `Possessive`, `PossessiveCaps`, `theActor`, `SupportObj`, `PluralObj`, `DecideAgainst` | adaptación | API inglesa de textos: INFSP6 tiene rutinas propias para el español |

## Núcleo

| Función | Estado | Prueba o motivo |
|---|---|---|
| `parser.h`, `verblib.h` | equivalente | INFSP6 usa sin modificar todo lo que no aparece en esta tabla |
| `BestGuess` | pendiente (PR 13) | entre objetos iguales elige al azar; el inglés, siempre el mismo |
| `AskPlayer` | pendiente (PR 13) | «¿Cuál concretamente…?» no siempre muestra todos los candidatos |
| `Indefart` | pendiente (PR 14) | pone la «a» ante nombres propios de cosas |
| `ChangePlayer` | pendiente (PR 14) | nombra mal el cuerpo que abandona el protagonista |
| `Identical` | equivalente | compara además los adjetivos y los nombres por género |
| `PrefaceByArticle` | equivalente | añade `gender` y los artículos españoles. Lo que cambia en `articles` está en su fila |
| `TryGivenObject` | equivalente | copia al día con la 6.12.8, que además mantiene `nombreusado` |
| `DictionaryLookup` | equivalente | busca una palabra en el diccionario, con las letras españolas |
| `CDefart` | equivalente | envoltura: `regresiones: protagonista_con_mayuscula` |

## Otros comportamientos

| Función | Estado | Prueba o motivo |
|---|---|---|
| `parser_inflection` | pendiente (PR 8) | sin efecto en los nombres, porque la `ParseNoun` española responde antes. Solo leído |
| `Preposiciones equivalentes` | pendiente (PR 10) | «siéntate dentro de», «mira encima de» y «ata X con Y» no se entienden; «siéntate en», «mira sobre» y «ata X a Y», sí |
| `Sentarse en una puerta no la cruza` | pendiente (PR 7) | «siéntate en la puerta» la cruza |
