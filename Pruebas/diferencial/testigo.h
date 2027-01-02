! Testigo: anota las acciones, los errores del parser y los mensajes, y vuelca el
! estado del juego cada vez que se va a pedir una orden. Solo usa puntos de
! extensión del núcleo, iguales en los dos idiomas, y no necesita DEBUG. Se
! incluye entre "Parser" y "VerbLib". Lo que escribe lo lee ../comparador.py.
!
!   %%T turno=... ...                       principio del volcado
!   %%O CLAVE en=CLAVE atributo ...         un objeto
!   %%A actor acción objeto segundo         una acción
!   %%R actor acción objeto segundo         una orden dada a un personaje
!   %%X número                              un error del parser; desde 100, un
!                                           rechazo con el mensaje número - 100
!   %%M acción número                       un mensaje de la biblioteca
!   %%D                                     no cabían todas las anotaciones
!   %%F                                     final del volcado

Property clave;
Property cuenta;
Property tema;

Constant MAX_ANOTACIONES = 60;
Constant CAMPOS_ANOTACION = 5;
Array anotaciones --> MAX_ANOTACIONES * CAMPOS_ANOTACION;
Global num_anotaciones;
Global accion_anotada;  ! GamePreRoutine acaba de anotar una acción
Global orden_anotada;   ! desde el último volcado hay algo más que mensajes

[ Anota tipo a b c d  i;
    if (num_anotaciones < MAX_ANOTACIONES) {
        i = num_anotaciones * CAMPOS_ANOTACION;
        anotaciones-->i = tipo;
        anotaciones-->(i+1) = a;
        anotaciones-->(i+2) = b;
        anotaciones-->(i+3) = c;
        anotaciones-->(i+4) = d;
    }
    num_anotaciones++;
    if (tipo ~= 'm') orden_anotada = true;
];

[ AnotaError e; Anota('x', e); ];

! Antes de leer una orden, el núcleo pasa por aquí con Prompt; antes de una
! pregunta de sí o no, con los mensajes de abandonar o de reiniciar.
Object LibraryMessages
  with before [;
      Prompt:
        Vuelca();
        rfalse;
      Quit, Restart:
        Anota('m', action, lm_n);
        Vuelca();
        rfalse;
      Miscellany:
        Anota('m', action, lm_n);
        ! Rechazos del parser que no pasan por ParserError: orden vacía, «oops»,
        ! repetir y hablar con quien no puede escuchar.
        if (lm_n == 10 or 14 or 15 or 16 || (lm_n >= 20 && lm_n <= 25))
            AnotaError(100 + lm_n);
        rfalse;
      default:
        Anota('m', action, lm_n);
        rfalse;
    ];

[ ParserError e; AnotaError(e); rfalse; ];

! El núcleo pone inp1 o inp2 a 1 si lo escrito es un número o un tema, no un objeto.
[ Argumento valor inp;
    if (inp == 1) return 1;
    return valor;
];

[ GamePreRoutine;
    Anota('a', actor, action, Argumento(noun, inp1), Argumento(second, inp2));
    accion_anotada = true;
    rfalse;
];

! Va en player.orders. El núcleo lo llama con cada acción, justo después de
! GamePreRoutine, y también con cada orden a un personaje, que es lo que se anota.
[ AnotaOrden;
    if (accion_anotada) { accion_anotada = false; rfalse; }
    if (actor ~= player) 
        Anota('r', actor, action, Argumento(noun, inp1), Argumento(second, inp2));
    rfalse;
];

[ EscribeAccion a t;
    switch (a) {
      ##NotUnderstood: print "NotUnderstood"; rtrue;
      ##Miscellany: print "Miscellany"; rtrue;
      ##ListMiscellany: print "ListMiscellany"; rtrue;
    }
    if (a >= 4096) { print "falsa", a - 4096; rtrue; }
    #Ifdef TARGET_ZCODE;
    ! Tras las propiedades van los 48 atributos y, después, las acciones.
    t = #identifiers_table;
    t = t + 2*(t-->0) + 2*48;
    #Ifnot;
    t = #identifiers_table-->6;
    #Endif;
    print (string) t-->a;
];

[ EscribeClave o;
    if (o == 0) { print "-"; rtrue; }
    if (metaclass(o) ~= Object) { print "valor"; rtrue; }
    if (o == selfobj) print "JUGADOR";
    else if (o provides clave) print (string) o.clave;
    else if (o == thedark) print "OSCURIDAD";
    else if (o in Compass) print "DIR", o.door_dir;
    else print "SIN_CLAVE";
];

[ Vuelca o i;
    ! Las acciones de control, como la de guardar, no pasan por GamePreRoutine.
    ! Se conocen por el primer mensaje, que siempre es el primero que se anota.
    if (num_anotaciones && ~~orden_anotada)
        Anota('c', anotaciones-->1, anotaciones-->2);

    print "^%%T turno=", turns, " puntos=", score, " fin=", deadflag,
        " lugar=", (EscribeClave) location,
        " lugar_real=", (EscribeClave) real_location,
        " jugador=", (EscribeClave) player,
        " actor=", (EscribeClave) actor, "^";
    ! Lo que no tiene padre ni clave es de la biblioteca, no del mundo.
    objectloop (o ofclass Object && (o provides clave || (parent(o) && ~~(o in Compass)))) {
        print "%%O ", (EscribeClave) o, " en=", (EscribeClave) parent(o);
        if (o has open) print " open";
        if (o has locked) print " locked";
        if (o has on) print " on";
        if (o has worn) print " worn";
        if (o has light) print " light";
        if (o has visited) print " visited";
        if (o has moved) print " moved";
        if (o has scored) print " scored";
        if (o has concealed) print " concealed";
        if (o has absent) print " absent";
        if (o provides cuenta) print " cuenta=", o.cuenta;
        new_line;
    }
    if (num_anotaciones > MAX_ANOTACIONES) {
        print "%%D^";
        num_anotaciones = MAX_ANOTACIONES;
    }
    for (i=0 : i<num_anotaciones : i++)
        EscribeAnotacion(anotaciones + i*CAMPOS_ANOTACION*WORDSIZE);
    print "%%F^";
    num_anotaciones = 0;
    orden_anotada = false;
];

[ EscribeAnotacion a;
    switch (a-->0) {
      'm': print "%%M ", (EscribeAccion) a-->1, " ", a-->2;
      'x': print "%%X ", a-->1;
      'c':
        print "%%A JUGADOR ", (EscribeAccion) a-->1;
        ! Aquí Miscellany es una pregunta del parser o un deshacer: lo dice el número.
        if (a-->1 == ##Miscellany) print ".", a-->2;
        print " - -";
      'a', 'r':
        if (a-->0 == 'a') print "%%A "; else print "%%R ";
        print (EscribeClave) a-->1, " ", (EscribeAccion) a-->2, " ",
            (EscribeClave) a-->3, " ", (EscribeClave) a-->4;
    }
    new_line;
];
