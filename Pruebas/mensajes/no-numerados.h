! Lo que imprime la biblioteca sin que sea un mensaje numerado. Lo incluye
! mensajes.inf, que llama a NoNumerados una vez por voz.
!
! Cada línea da lo que se imprime y, tras « = », cómo sale. Ninguno depende del
! objeto de las situaciones: por eso el título acaba en «|todos».

[ Titulo texto; print "^%%M ", (string) texto, "|todos^"; ];

! --- Números ---------------------------------------------------------------

Array centenas table 200 300 400 500 600 700 800 900 201 316 999;
Array millares table 1000 1001 1100 1999 2000 2022 3500 10000 21000 31000 32767;
Array negativos table (-1) (-10) (-16) (-21) (-100) (-101) (-999) (-1000) (-32767);

[ UnNumero n; print n, " = ", (number) n, "^"; ];

[ Lista numeros i; for (i = 1 : i <= numeros-->0 : i++) UnNumero(numeros-->i); ];

[ Numeros n;
    for (n = 0 : n < 200 : n++) {
        if (n % 10 == 0) print "^%%M números de ", n, " a ", n + 9, "|todos^";
        UnNumero(n);
    }
    Titulo("centenas"); Lista(centenas);
    Titulo("millares"); Lista(millares);
    Titulo("números negativos"); Lista(negativos);
];

! --- Hora ------------------------------------------------------------------

[ UnaHora h m; print h, ":", m / 10, m % 10, " = "; LanguageTimeOfDay(h, m); new_line; ];

[ Horas desde h;
    for (h = desde : h < desde + 12 : h++) UnaHora(h, 0);
    UnaHora(desde, 5); UnaHora(desde + 1, 10); UnaHora(desde + 11, 59);
];

! --- Direcciones -----------------------------------------------------------

[ Direcciones o;
    objectloop (o in Compass) print (name) o, " = ", (LanguageDirection) o.door_dir, "^";
];

! --- Artículos y contracciones ---------------------------------------------

Object guantes "guantes" with name 'guantes', has pluralname;
Object aguila "águila"  ! femenino con «el»
  with name 'aguila', articles "El" "el" "un",
  has female;
Object pan "pan" with name 'pan', article "algo de";

[ Articulos titulo o;
    print "^%%M artículos y contracciones (", (string) titulo, ")|todos^";
    print "(the) = ", (the) o, "^";
    print "(The) = ", (The) o, "^";
    print "(a) = ", (a) o, "^";
    print "(A) = ", (A) o, "^";
    print "(el_) = ", (el_) o, "^";
    print "(un_) = ", (un_) o, "^";
    print "(del) = ", (del) o, "^";
    print "(_Del) = ", (_Del) o, "^";
    print "(al) = ", (al) o, "^";
    print "(_Al) = ", (_Al) o, "^";
];

! --- Infinitivos -----------------------------------------------------------

! Los verbos salen del diccionario, así que ninguno queda sin cubrir. Los que la
! gramática declara juntos comparten número y salen juntos.

Constant MAX_VERBOS = 600;
Array verbos --> MAX_VERBOS;
Array num_verbo --> MAX_VERBOS;    ! el de la gramática de cada uno
Array reflexivos -> MAX_VERBOS;    ! acaba en -me, -te o -se, que cambian con la voz
Global cuantos_verbos;

Constant MAX_LETRAS = 40;
Array letras -> MAX_LETRAS;
Array otras_letras -> MAX_LETRAS;

[ Palabra p; print (address) p; ];

! Da dónde acaba la palabra en el array; empieza en WORDSIZE.
[ Deletrea donde p; return WORDSIZE + PrintToBuffer(donde, MAX_LETRAS - WORDSIZE, Palabra, p); ];

[ VaDelante p q  i fin otro_fin;
    fin = Deletrea(letras, p); otro_fin = Deletrea(otras_letras, q);
    for (i = WORDSIZE : i < fin && i < otro_fin : i++)
        if (letras->i ~= otras_letras->i) return letras->i < otras_letras->i;
    return fin < otro_fin;
];

[ EsReflexivo p  fin;
    fin = Deletrea(letras, p);
    if (letras->(fin - 1) ~= 'e') rfalse;
    if (letras->(fin - 2) == 'm' or 't' or 's') rtrue;
    rfalse;
];

[ NumeroDeVerbo p;
    #Ifdef TARGET_ZCODE; return p->#dict_par2;
    #Ifnot; return (p->#dict_par2) * 256 + p->(#dict_par2 + 1);
    #Endif;
];

[ BuscaVerbos  p largo n i;
    #Ifdef TARGET_ZCODE;
    p = HDR_DICTIONARY-->0;
    p = p + p->0 + 1;  ! tras los separadores
    largo = p->0; n = (p + 1)-->0; p = p + 3;
    #Ifnot;
    p = #dictionary_table;
    largo = DICT_WORD_SIZE + 7; n = p-->0; p = p + WORDSIZE;
    #Endif;
    for ( : n > 0 : n--, p = p + largo) {
        if ((p->#dict_par1) & 1 == 0 || p == 'zm') continue;
        if (cuantos_verbos == MAX_VERBOS) { print "[** Hay demasiados verbos **]"; return; }
        ! El orden de las letras con tilde en el diccionario depende del formato.
        for (i = cuantos_verbos++ : i > 0 && VaDelante(p, verbos-->(i - 1)) : i--)
            verbos-->i = verbos-->(i - 1);
        verbos-->i = p;
    }
    for (i = 0 : i < cuantos_verbos : i++) {
        num_verbo-->i = NumeroDeVerbo(verbos-->i);
        reflexivos->i = EsReflexivo(verbos-->i);
    }
];

! Da los del mismo verbo que el número i, si es el primero de ellos.
[ Infinitivos i  j;
    for (j = 0 : j < i : j++)
        if (num_verbo-->j == num_verbo-->i && reflexivos->j == reflexivos->i) return;
    print "^%%M infinitivos de ", (address) verbos-->i;
    if (reflexivos->i) print " (en -me, -te o -se)";
    print "|todos^";
    for ( : j < cuantos_verbos : j++)
        if (num_verbo-->j == num_verbo-->i && reflexivos->j == reflexivos->i) {
            print (address) verbos-->j, " = "; LanguageVerb(verbos-->j); new_line;
        }
];

! --- Dialecto --------------------------------------------------------------

[ Dialecto antes;
    antes = dialecto_sudamericano;
    Titulo("verbo coger según el dialecto");
    print "(coge) = ", (coge) "r", "^";
    print "(MCoge) = ", (MCoge) "r", "^";
    print "(MMCoge) = ", (MMCoge) "R", "^";
    Titulo("respuestas de DIALECTO");
    DialectoSub(); DialectoSudSub(); DialectoCastSub();
    dialecto_sudamericano = antes;
];

[ NoNumerados  i;
    if (cuantos_verbos == 0) BuscaVerbos();
    Numeros();
    Titulo("horas de la mañana"); Horas(0);
    Titulo("horas de la tarde"); Horas(12);
    Titulo("direcciones"); Direcciones();
    Articulos("el gorro", gorro);
    Articulos("los guantes", guantes);
    Articulos("la llave", llave);
    Articulos("las botas", botas);
    Articulos("el águila", aguila);
    ! Detrás de un artículo «el»: en Glulx, (del) depende de lo último que se imprimió.
    Articulos("agua, sin artículo", agua);
    Articulos("Ana", ana);
    Articulos("algo de pan", pan);
    Articulos("el protagonista", player);
    for (i = 0 : i < cuantos_verbos : i++) Infinitivos(i);
    Dialecto();
];
