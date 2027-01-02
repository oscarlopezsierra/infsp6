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
| `Answer: answer topic 'to' creature` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `noun` es `'la'`: `diferencial: responder con un tema con artículo` |
| `Ask: ask creature 'about' topic` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `second` es `'la'`: `diferencial: preguntar por un tema con artículo` |
| `AskFor: ask creature 'for' noun` | equivalente | `diferencial: pedir algo a alguien` |
| `AskTo: ask/tell creature 'to' topic` | pendiente (PR 12) | falta la acción: «pide a ana que coja la llave» no se entiende. Sí «ana, coge la llave»: `diferencial: orden a un personaje: pedir que haga algo con «ask»`, `diferencial: orden a un personaje: pedir que haga algo con «tell»` |
| `AskTo: ask 'that' creature topic` | pendiente (PR 12) | falta la acción: «pide a ana que coja la llave» no se entiende. Sí «ana, coge la llave»: `diferencial: orden a un personaje: pedir que haga algo con «ask that»` |
| `Attack: attack noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Blow: blow held` | adaptación | «sopla la llave». Si no se lleva, el inglés la coge antes y el español sopla sin cogerla, como pide «sopla la vela»: `diferencial: soplar algo que no se lleva`. Con la llave en la mano, hace lo mismo: `diferencial: comer, beber y soplar` |
| `Mild: bother` | equivalente | `diferencial: maldecir` |
| `Mild: bother topic` | equivalente | `diferencial: maldecir` |
| `Burn: burn noun` | equivalente | `diferencial: quemar` |
| `Burn: burn noun 'with' held` | pendiente (PR 10) | «quema la caja con la llave» funciona; «enciende la caja con la llave» no se entiende. Con un objeto `switchable` será una adaptación: «quema X con Y»: `diferencial: encender algo con otra cosa` |
| `Buy: buy noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Take: carry/get/hold/take multi` | equivalente | `diferencial: coger, meter y sacar`. Con «todo», el orden de los objetos es otro |
| `Remove: carry/get/hold/take multiinside 'from'/'off' noun` | equivalente | `diferencial: coger, meter y sacar` |
| `Inv: carry/hold/take 'inventory'` | equivalente | `diferencial: inventario` |
| `Climb: climb noun` | equivalente | `diferencial: trepar y saltar` |
| `Climb: climb 'up'/'over' noun` | equivalente | `diferencial: trepar y saltar` |
| `Close: close noun` | equivalente | `diferencial: cerradura` |
| `Close: close 'up' noun` | equivalente | `diferencial: cerrar del todo` |
| `SwitchOff: close/switch/turn 'off' noun` | equivalente | `diferencial: encender y apagar`, `diferencial: esperar y mirar` |
| `Consult: consult noun 'about' topic` | equivalente | `diferencial: consultar` |
| `Consult: consult noun 'on' topic` | equivalente | `diferencial: consultar` |
| `Cut: cut noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Dig: dig noun` | equivalente | `diferencial: cavar` |
| `Dig: dig noun 'with' held` | equivalente | `diferencial: cavar` |
| `Dig: dig 'in' noun` | equivalente | `diferencial: cavar` |
| `Dig: dig 'in' noun 'with' held` | equivalente | `diferencial: cavar` |
| `Disrobe: disrobe multi` | pendiente (PR 9) | «quítate el sombrero y el abrigo» no admite varios objetos: `diferencial: quitarse varias prendas` |
| `Drink: drink noun` | equivalente | `diferencial: comer, beber y soplar` |
| `Drop: drop multiheld` | equivalente | `diferencial: coger, meter y sacar` |
| `Insert: drop multiexcept 'in'/'into'/'down' noun` | equivalente | `diferencial: sacar y meter varios objetos` |
| `PutOn: drop/put multiexcept 'on'/'onto' noun` | equivalente | `diferencial: poner varios objetos sobre algo` |
| `Eat: eat held` | equivalente | `diferencial: comer, beber y soplar` |
| `Empty: empty noun` | equivalente | `diferencial: vaciar` |
| `Empty: empty 'out' noun` | equivalente | `diferencial: vaciar` |
| `Empty: empty noun 'out'` | equivalente | `diferencial: vaciar` |
| `EmptyT: empty noun 'to'/'into'/'on'/'onto' noun` | equivalente | `diferencial: vaciar en otro sitio` |
| `GoIn: enter/in` | equivalente | `diferencial: entrar y salir del lugar` |
| `Enter: enter/go noun` | equivalente | `diferencial: subirse y bajarse` |
| `Examine: examine/read noun` | equivalente | `diferencial: mirar y registrar`, `diferencial: esperar y mirar` |
| `Exit: exit/stand` | equivalente | `diferencial: subirse y bajarse` |
| `Exit: exit/leave noun` | adaptación | «sal del baúl» hace salir igual, pero pasa antes por `GetOff` y `Exit` llega sin objeto: `diferencial: salir de algo nombrándolo` |
| `Fill: fill noun` | equivalente | `diferencial: llenar` |
| `Fill: fill noun 'from' noun` | pendiente (PR 10) | «llena la caja del baúl» no se entiende: `diferencial: llenar con algo` |
| `Exit: get 'out'/'off'/'up' 'of'/'from' noun` | adaptación | «sal del baúl» hace salir igual, pero pasa antes por `GetOff` y `Exit` llega sin objeto: `diferencial: salir de algo nombrándolo` |
| `Enter: get 'in'/'into'/'on'/'onto' noun` | equivalente | `diferencial: subirse y bajarse` |
| `GetOff: get 'off' noun` | equivalente | `diferencial: subirse y bajarse` |
| `Give: give creature held reverse` | equivalente | `diferencial: dar` |
| `Give: give held 'to' creature` | equivalente | `diferencial: dar` |
| `Give: give 'over' held 'to' creature` | equivalente | `diferencial: dar` |
| `VagueGo: go/leave` | equivalente | `diferencial: ir en una dirección` |
| `Go: go/leave noun=ADirection` | equivalente | `diferencial: ir en una dirección` |
| `Exit: go 'out'/'outside'` | pendiente (PR 10) | «ve fuera» baja del soporte, pero como `Go`, y sale también del lugar; en inglés es `Exit`: `diferencial: ir fuera desde encima de algo` |
| `GoIn: go 'in'/'inside'` | equivalente | `diferencial: entrar y salir del lugar` |
| `Enter: go/leave 'into'/'in'/'inside'/'through' noun` | equivalente | `diferencial: meterse en un recipiente y salir` |
| `Insert: insert multiexcept 'in'/'into' noun` | equivalente | `diferencial: sacar y meter varios objetos` |
| `Inv: inventory` | equivalente | `diferencial: inventario` |
| `InvTall: inventory 'tall'` | equivalente | `diferencial: inventario` |
| `InvWide: inventory 'wide'` | equivalente | `diferencial: inventario` |
| `Jump: jump` | equivalente | `diferencial: trepar y saltar` |
| `JumpIn: jump 'in' noun` | equivalente | `diferencial: trepar y saltar` |
| `JumpIn: jump 'into' noun` | equivalente | `diferencial: trepar y saltar` |
| `JumpOn: jump 'on' noun` | pendiente (PR 10) | «salta arriba de la mesa» funciona; «salta encima de la mesa» no se entiende: `diferencial: saltar encima de algo` |
| `JumpOn: jump 'upon' noun` | equivalente | `diferencial: trepar y saltar` |
| `JumpOver: jump 'over' noun` | equivalente | `diferencial: trepar y saltar` |
| `Kiss: kiss creature` | equivalente | `diferencial: besar, despertar y atacar a alguien` |
| `Listen: listen` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Listen: listen noun` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Listen: listen 'to' noun` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Lock: lock noun 'with' held` | equivalente | `diferencial: cerradura` |
| `Look: look` | equivalente | `diferencial: esperar y mirar` |
| `Examine: look 'at' noun` | equivalente | `diferencial: mirar y registrar` |
| `Search: look 'inside'/'in'/'into'/'through'/'on' noun` | equivalente | `diferencial: mirar y registrar` |
| `LookUnder: look 'under' noun` | equivalente | `diferencial: mirar y registrar` |
| `Consult: look 'up' topic 'in' noun` | equivalente | `diferencial: consultar` |
| `Examine: look noun=ADirection` | equivalente | `diferencial: mirar y registrar` |
| `Examine: look 'to' noun=ADirection` | equivalente | `diferencial: mirar y registrar` |
| `No: no` | adaptación | se responde con «nx»: `diferencial: decir sí, no y perdón`. «No» es la dirección noroeste, salvo en las preguntas de sí o no: `diferencial: responder «no» sin que haya una pregunta` |
| `Open: open noun` | equivalente | `diferencial: cerradura` |
| `Unlock: open/pry/unlock noun 'with' held` | equivalente | `diferencial: cerradura`, `diferencial: abrir con llave y hacer palanca` |
| `Take: peel noun` | equivalente | `diferencial: coger de varias formas` |
| `Take: peel 'off' noun` | equivalente | `diferencial: coger de varias formas` |
| `Take: pick 'up' multi` | equivalente | `diferencial: coger de varias formas` |
| `Take: pick multi 'up'` | equivalente | `diferencial: coger de varias formas` |
| `Pray: pray` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Unlock: pry 'apart'/'open' noun 'with' held` | equivalente | `diferencial: abrir con llave y hacer palanca` |
| `Unlock: pry noun 'apart'/'open' 'with' held` | equivalente | `diferencial: abrir con llave y hacer palanca` |
| `Pull: pull noun` | equivalente | `diferencial: empujar y tirar` |
| `Push: push noun` | equivalente | `diferencial: empujar y tirar` |
| `PushDir: push noun noun` | pendiente (PR 7) | «empuja la caja al norte» coge la caja, como `Transfer`. «Empuja la caja hacia el norte» funciona: `diferencial: empujar a una dirección` |
| `Transfer: push noun 'to' noun` | equivalente | `diferencial: transferir` |
| `Insert: put multiexcept 'in'/'inside'/'into' noun` | equivalente | `diferencial: coger, meter y sacar` |
| `Wear: put 'on' multiheld` | pendiente (PR 9) | «ponte» no admite varios objetos: `diferencial: ponerse varias prendas con «put on»` |
| `Drop: put 'down' multiheld` | equivalente | `diferencial: coger y dejar varios objetos` |
| `Drop: put multiheld 'down'` | equivalente | `diferencial: coger y dejar varios objetos` |
| `Consult: read 'about' topic 'in' noun` | equivalente | `diferencial: consultar` |
| `Consult: read topic 'in' noun` | equivalente | `diferencial: consultar` |
| `Disrobe: remove worn` | pendiente (PR 7) | si se ordena a un personaje, lo hace el protagonista: `diferencial: orden a un personaje: quitar con «quita»` |
| `Remove: remove multi` | pendiente (PR 9) | «quita la moneda» y «quita la moneda de la caja» funcionan, pero no con varios objetos ni con «todo»: `diferencial: quitar varios objetos`. «Quita la moneda» llega como `Take`, una adaptación |
| `Remove: remove multiinside 'from' noun` | pendiente (PR 9) | «quita la moneda» y «quita la moneda de la caja» funcionan, pero no con varios objetos ni con «todo»: `diferencial: quitar varios objetos de un recipiente` |
| `Rub: rub noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Search: search noun` | equivalente | `diferencial: mirar y registrar` |
| `Set: set noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `SetTo: set noun 'to' special` | pendiente (PR 7) | «ajusta la lámpara a 5» deja `second` a 0: `diferencial: ajustar a un valor` |
| `Strong: shit` | equivalente | `diferencial: maldecir` |
| `Strong: shit topic` | equivalente | `diferencial: maldecir` |
| `Show: show creature held reverse` | equivalente | `diferencial: mostrar` |
| `Show: show held 'to' creature` | equivalente | `diferencial: mostrar` |
| `Sing: sing` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Enter: sit 'on' 'top' 'of' noun` | pendiente (PR 10) | «siéntate encima de la mesa» no se entiende; «siéntate en la mesa», sí: `diferencial: sentarse encima de algo` |
| `Enter: sit 'on'/'in'/'inside' noun` | equivalente | `diferencial: subirse y bajarse` |
| `Sleep: sleep` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Smell: smell` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Smell: smell noun` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Sorry: sorry` | equivalente | `diferencial: decir sí, no y perdón` |
| `Squeeze: squeeze noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Exit: stand 'up'` | equivalente | `diferencial: subirse y bajarse` |
| `Enter: stand 'on' noun` | adaptación | «sube a la mesa»: `diferencial: subirse y bajarse` |
| `Swim: swim` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Swing: swing noun` | equivalente | `diferencial: columpiarse` |
| `Swing: swing 'on' noun` | equivalente | `diferencial: columpiarse` |
| `SwitchOn: switch noun` | equivalente | `diferencial: encender y apagar` |
| `SwitchOn: switch/turn noun 'on'` | equivalente | `diferencial: encender y apagar` |
| `SwitchOff: switch/turn noun 'off'` | equivalente | `diferencial: encender y apagar` |
| `SwitchOn: switch/turn 'on' noun` | equivalente | `diferencial: encender y apagar`, `diferencial: esperar y mirar` |
| `Disrobe: take 'off' multiheld` | pendiente (PR 9) | «quítate el sombrero y el abrigo» no admite varios objetos: `diferencial: quitarse varias prendas con «take off»` |
| `Taste: taste noun` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Tell: tell creature 'about' topic` | pendiente (PR 7) | el tema que recibe el juego es el artículo: con «la llave», `second` es `'la'`: `diferencial: hablar de un tema con artículo` |
| `Think: think` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `ThrowAt: throw noun` | adaptación | «lanza la llave» pregunta a dónde, en lugar de responder que no serviría de nada: `diferencial: lanzar sin destino` |
| `ThrowAt: throw held 'at'/'against'/'on'/'onto' noun` | pendiente (PR 10) | «lanza la llave contra la caja» funciona: `diferencial: lanzar contra algo`. «Lanza la llave sobre la mesa» no se entiende: `diferencial: lanzar sobre algo` |
| `Tie: tie noun` | equivalente | `diferencial: atar` |
| `Tie: tie noun 'to' noun` | equivalente | `diferencial: atar` |
| `Touch: touch noun` | equivalente | `diferencial: escuchar, oler, probar y tocar` |
| `Transfer: transfer noun 'to' noun=NotPlayer` | equivalente | `diferencial: transferir` |
| `Take: transfer noun 'to' noun=IsPlayer` | pendiente (PR 7) | «transfiere la llave a mí» no se entiende: `diferencial: transferirse algo` |
| `Turn: turn noun` | equivalente | `diferencial: golpear, cortar y otras acciones con un objeto` |
| `Wait: wait` | equivalente | `diferencial: esperar y mirar` |
| `Wake: wake` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Wake: wake 'up'` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `WakeOther: wake creature` | equivalente | `diferencial: besar, despertar y atacar a alguien` |
| `WakeOther: wake creature 'up'` | equivalente | `diferencial: besar, despertar y atacar a alguien` |
| `WakeOther: wake 'up' creature` | equivalente | `diferencial: besar, despertar y atacar a alguien` |
| `WaveHands: wave` | equivalente | `diferencial: dormir, despertar y otras acciones sin objeto` |
| `Wave: wave noun` | equivalente | `diferencial: agitar` |
| `Wave: wave noun 'at' noun` | pendiente (PR 10) | «agita la llave a ana» no se entiende: `diferencial: agitar algo a alguien` |
| `WaveHands: wave 'at' noun` | pendiente (PR 10) | «saluda a ana» no se entiende: `diferencial: saludar a alguien` |
| `Wear: wear multiheld` | pendiente (PR 9) | «ponte» no admite varios objetos: `diferencial: ponerse varias prendas` |
| `Yes: yes` | equivalente | `diferencial: decir sí, no y perdón` |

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
| `orders` | pendiente (PR 7) | «ana, sube», «ana, baja» y «ana, quita el sombrero» las ejecuta el protagonista: `diferencial: orden a un personaje: subir`, `diferencial: orden a un personaje: bajar`, `diferencial: orden a un personaje: quitar con «quita»` |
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
