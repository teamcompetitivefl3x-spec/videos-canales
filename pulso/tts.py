"""Genera la narración frase por frase y guarda tiempos exactos (timeline.json + narracion.wav)."""
import re, json, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

GUION = "/home/claude/piloto/guion.md"
VOICE = sys.argv[1] if len(sys.argv) > 1 else "em_alex"
SPEED = 1.0
SR = 24000
GAP_SENT = 0.28   # pausa entre frases
GAP_PARA = 0.60   # pausa entre párrafos
GAP_SECT = 1.10   # pausa entre secciones
import os
PAUSAS = {int(k): float(v) for k, v in json.loads(os.environ.get("PAUSAS", "{}")).items()}  # pausa extra tras la frase i: PAUSAS='{"0": 1.0}'

# Pronunciación para el TTS (el texto en pantalla no cambia)
PRON = [
    (r"\bChaNJestimate\b", "Chan Yestiméit"), (r"\bZestimate\b", "Sestiméit"), (r"\bZillow Prize\b", "Sílou Práis"),
    (r"\bZillow Offers\b", "Sílou Ófers"), (r"\bZillow\b", "Sílou"), (r"\biBuying\b", "ái báiin"), (r"\bOpendoor\b", "Óupen dor"),
    (r"\bOfferpad\b", "Ófer pad"), (r"\bRedfin\b", "Rédfin"), (r"\bKeyBanc\b", "Ki Bank"), (r"\bRich Barton\b", "Rich Bárton"),
    (r"\bBarton\b", "Bárton"), (r"\bStan Humphries\b", "Stan Jámfris"), (r"\bBloomberg\b", "Blúmberg"), (r"\bSeattle\b", "Siátel"),
    (r"\bPhoenix\b", "Fínix"), (r"\b2006\b", "dos mil seis"), (r"\b2017\b", "dos mil diecisiete"), (r"\b2018\b", "dos mil dieciocho"),
    (r"\b2019\b", "dos mil diecinueve"), (r"\b2020\b", "dos mil veinte"), (r"\b2021\b", "dos mil veintiuno"), (r"\b2024\b", "dos mil veinticuatro"),
    (r"\bThe Wall Street Journal\b", "De Guol Strit Yérnal"), (r"\bThe Guardian\b", "De Gárdian"), (r"\bHayley Hatsi\b", "Jéili Játsi"),
    (r"\bMelbourne\b", "Mélburn"), (r"\bReshmi Bennett\b", "Réshmi Bénet"), (r"\bDustin Todd Rennells\b", "Dástin Tod Rénels"), (r"\bRennells\b", "Rénels"),
    (r"\bCharlotte Dodds\b", "Shárlot Dods"), (r"\bGodzilla\b", "Godsíla"), (r"\bQuinta Fuerza\b", "Quinta Fuerza"),
    (r"\bSaint-Jérôme\b", "San Yeróm"), (r"\bQuebec\b", "Kebék"), (r"\bCostco\b", "Cóstco"), (r"\bKarine Dulude\b", "Karín Dulúd"),
    (r"\bCTV\b", "ce te ve"), (r"\bGrand-Héron\b", "Gran Erón"), (r"\bValmont\b", "Valmón"), (r"\bPickle\b", "Píkol"),
    (r"\bSeoul Economic Daily\b", "Seúl Económic Déili"), (r"\bDetroit\b", "Detróit"), (r"\bNeil Dueweke\b", "Nil Duéueki"),
    (r"\bKia Sportage\b", "Kía Spórtach"), (r"\bKia\b", "Kía"), (r"\bMarcus Kelley\b", "Márcus Kéli"), (r"\bMarcus\b", "Márcus"),
    (r"\bleasing\b", "lísin"), (r"\bCarEdge\b", "Car Edch"), (r"\bBMW\b", "be eme doble ve"), (r"\bNueva Jersey\b", "Nueva Yérsei"),
    (r"\bDriveCentric\b", "Dráiv Séntric"), (r"\bCascanueces\b", "Cascanueces"), (r"\bMontreal\b", "Montreal"),
    (r"\bGPT-4\.5\b", "yi pi ti cuatro punto cinco"), (r"\bLlama 3\.1\b", "Lama tres punto uno"), (r"\bAlan Turing\b", "Álan Tiúring"),
    (r"\bTuring\b", "Tiúring"), (r"\bMind\b", "Máind"), (r"\bJoseph Weizenbaum\b", "Yósef Uáisenbaum"), (r"\bWeizenbaum\b", "Uáisenbaum"),
    (r"\bEliza Doolittle\b", "Elisa Dúlitel"), (r"\bELIZA\b", "Elisa"), (r"\bEugene Goostman\b", "Iuyín Gústman"), (r"\bEugene\b", "Iuyín"),
    (r"\bRoyal Society\b", "Róial Sosáieti"), (r"\bReading\b", "Réding"), (r"\bAI21 Labs\b", "Ei Ai tuenti uán Labs"),
    (r"\bHuman or Not\b", "Jiúman or Not"), (r"\bProlific\b", "Prolífic"), (r"\bCameron Jones\b", "Cámeron Yóuns"), (r"\bJones\b", "Yóuns"),
    (r"\bBen Bergen\b", "Ben Bérguen"), (r"\bBergen\b", "Bérguen"), (r"\bPNAS\b", "pe ene a ese"), (r"\bCanterbury\b", "Cánterberi"),
    (r"\bPhilosophy of Science\b", "Filósofi of Sáiens"), (r"\bGPT-4 Turbo\b", "yi pi ti cuatro Túrbo"), (r"\bDaniel Dennett\b", "Dániel Dénet"),
    (r"\bSan Diego\b", "San Diego"), (r"\bMIT\b", "em ai ti"),
    (r"128\.000", "ciento veintiocho mil"), (r"5,5 millones", "cinco coma cinco millones"), (r"\b23 de diciembre\b", "veintitrés de diciembre"),
    (r"\b46 %", "cuarenta y seis por ciento"), (r"\bNature\b", "Néichur"), (r"\bGoogle Scholar\b", "Gúgol Skólar"),
    (r"\bXerox\b", "Sérox"), (r"\bKodak\b", "Kódak"), (r"\b42 %", "cuarenta y dos por ciento"), (r"\b94 %", "noventa y cuatro por ciento"),
    (r"\b500 años\b", "quinientos años"), (r"\bmicrofilm\b", "microfilm"),
    (r"\bGPT-Ada\b", "yi pi ti Éida"), (r"\bAda Lovelace\b", "Éida Lóvleis"), (r"\bVoyager\b", "Vóiayer"), (r"\bRISC-V\b", "Risk Fáiv"),
    (r"\bLinux\b", "Línux"), (r"\bKaiser Permanente\b", "Káiser Permanénte"), (r"\bKaiser\b", "Káiser"), (r"\bMichelle Gutierrez Vo\b", "Mishél Gutiérrez Vo"),
    (r"\bClaude Code\b", "Clod Cóud"), (r"\bCursor\b", "Kérsor"), (r"\bskills\.sh\b", "skils punto esh"), (r"\bJFrog\b", "Yei Frog"),
    (r"\bcookies\b", "cúkis"), (r"\bVercel\b", "Versél"), (r"\bOpus 5\.6\b", "Óupus cinco punto seis"), (r"\bSonnet 5\.6\b", "Sónet cinco punto seis"),
    (r"\b3D Builds\b", "tri di Bilds"), (r"\bGemini 4 Neon\b", "Yémini cuatro Níon"), (r"\bShopify\b", "Shópifai"), (r"\bEpic Games\b", "Épic Guéims"),
    (r"\bReuters\b", "Róiters"), (r"\bhardware\b", "járduer"), (r"\brankings?\b", "ránkin"), (r"\branking\b", "ránkin"), (r"\bMazda\b", "Másda"),
    (r"\bEIM1\b", "e i eme uno"), (r"\bquince mil mensajes\b", "quince mil mensajes"),
    (r"\bJeopardy!?", "Yépardi"), (r"\bwatsonx\b", "Uátson equis"), (r"\bWatson\b", "Uátson"), (r"\bKen Jennings\b", "Ken Yénings"),
    (r"\bJennings\b", "Yénings"), (r"\bBrad Rutter\b", "Brad Ráter"), (r"\bRutter\b", "Ráter"), (r"\bGinni Rometty\b", "Yíni Rométi"),
    (r"\bGarri Kaspárov\b", "Gárri Kaspárov"), (r"\bPhytel\b", "Fáitel"), (r"\bExplorys\b", "Explóris"), (r"\bMerge Healthcare\b", "Merch Jélzker"),
    (r"\bTruven Health Analytics\b", "Trúven Jelz Análitiks"), (r"\bWatson Health\b", "Uátson Jelz"), (r"\bMD Anderson\b", "eme de Ánderson"),
    (r"\bPwC\b", "pe doble ve ce"), (r"\bMemorial Sloan Kettering\b", "Memórial Slóun Kétering"), (r"\bAndrew Norden\b", "Ándru Nórden"),
    (r"\bSTAT\b", "Stat"), (r"\bFrancisco Partners\b", "Francisco Pártners"), (r"\bMerative\b", "Mérativ"), (r"\bterabytes\b", "terabáits"),
    (r"\bNew York Times\b", "Niu York Táims"), (r"\bNueva York\b", "Nueva York"), (r"\bDeep Blue\b", "Dip Blu"), (r"\bToronto\b", "Toronto"),
    (r"\b2011\b", "dos mil once"), (r"\b1997\b", "mil novecientos noventa y siete"), (r"\b2012\b", "dos mil doce"), (r"\b2015\b", "dos mil quince"),
    (r"\b2016\b", "dos mil dieciséis"), (r"\b2017\b", "dos mil diecisiete"), (r"\b2018\b", "dos mil dieciocho"), (r"\b2022\b", "dos mil veintidós"),
    (r"\b2023\b", "dos mil veintitrés"), (r"Más de 200 ", "Más de doscientos "), (r"2\.880", "dos mil ochocientos ochenta"), (r"\b16 terabáits", "dieciséis terabáits"),
    (r"\b74 programas", "setenta y cuatro programas"), (r"77\.147", "setenta y siete mil ciento cuarenta y siete"), (r"24\.000", "veinticuatro mil"),
    (r"21\.600", "veintiún mil seiscientos"), (r"2\.600 millones", "dos mil seiscientos millones"), (r"\b62 millones", "sesenta y dos millones"),
    (r"Casi 40 millones", "Casi cuarenta millones"), (r"más de 21 millones", "más de veintiún millones"), (r"\b90 %", "noventa por ciento"),
    (r"\b230 hospitales", "doscientos treinta hospitales"), (r"84\.000", "ochenta y cuatro mil"), (r"\b21 de enero", "veintiuno de enero"),
    (r"\b500 dólares\b", "quinientos dólares"), (r"\bun 1 seguido de 48 ceros\b", "un uno seguido de cuarenta y ocho ceros"),
    (r"\bVending-Bench 2\b", "Vénding Bench dos"), (r"\bVending-Bench\b", "Vénding Bench"), (r"\bAndon Labs\b", "Ándon Labs"),
    (r"16\.800 dólares", "dieciséis mil ochocientos dólares"), (r"\b17 de diciembre\b", "diecisiete de diciembre"), (r"\bcasi 6 veces\b", "casi seis veces"),
    (r"\bquindecillón\b", "quindecillón"),
    (r"\bGPT-6\.3 Astra\b", "yi pi ti seis punto tres Ástra"),
    (r"\b35 puntos de 42\b", "treinta y cinco puntos de cuarenta y dos"), (r"\b42 de 42\b", "cuarenta y dos de cuarenta y dos"),
    (r"\b666 participantes\b", "seiscientos sesenta y seis participantes"), (r"\b117 países\b", "ciento diecisiete países"), (r"\bShanghái\b", "Shangái"),
    (r"\bXiaohongshu\b", "Shiáo jong shú"), (r"\bHuawei\b", "Juáwei"), (r"\bAlek Safar\b", "Álek Safár"), (r"\bClockBench\b", "Clok bench"),
    (r"\b180 relojes\b", "ciento ochenta relojes"), (r"\b36 diseños\b", "treinta y seis diseños"), (r"\b89 %", "ochenta y nueve por ciento"),
    (r"\b13 %", "trece por ciento"), (r"\b52 modelos\b", "cincuenta y dos modelos"), (r"\b67 %", "sesenta y siete por ciento"),
    (r"\b100 % de", "cien por ciento de"), (r"\b2,5 %", "dos coma cinco por ciento"), (r"\b1988\b", "mil novecientos ochenta y ocho"),
    (r"\bHans Moravec\b", "Jans Móravek"), (r"\bMoravec\b", "Móravek"), (r"\bPrinceton\b", "Prínston"), (r"\bArvind Narayanan\b", "Árvind Naráianan"),
    (r"\b50 %", "cincuenta por ciento"), (r"\b88 %", "ochenta y ocho por ciento"), (r"\b91 %", "noventa y uno por ciento"),
    (r"\b24 de noviembre\b", "veinticuatro de noviembre"), (r"\b544 preguntas\b", "quinientas cuarenta y cuatro preguntas"),
    (r"\b96 y el 98 %", "noventa y seis y el noventa y ocho por ciento"), (r"\b86 %", "ochenta y seis por ciento"), (r"\b73 %", "setenta y tres por ciento"),
    (r"\b1993\b", "mil novecientos noventa y tres"), (r"\bAndrew Beal\b", "Ándru Bil"), (r"\bBeal\b", "Bil"),
    (r"\b3 al cubo\b", "tres al cubo"), (r"\b6 al cubo\b", "seis al cubo"), (r"\b3 a la quinta\b", "tres a la quinta"), (r"\bpor 3\b", "por tres"),
    (r"\bque 2\b", "que dos"), (r"\b33 años\b", "treinta y tres años"), (r"\b2 años\b", "dos años"),
    (r"\bTracebit\b", "Tréis bit"), (r"\bTetris\b", "Tétris"), (r"\bPong\b", "Pong"), (r"\bNetHack\b", "Net Jak"), (r"2,7 veces", "dos coma siete veces"), (r"\bSpace Invaders\b", "Spéis Invéiders"),
    (r"21 %", "veintiuno por ciento"), (r"4\.003", "cuatro mil tres"),
    (r"\b30 a 0\b", "treinta a cero"), (r"3\.030", "tres mil treinta"), (r"\bSkydive\b", "Skái dáiv"), (r"\bMac\b", "Mak"), (r"\bmouse\b", "máus"),
    (r"\b14 de diciembre\b", "catorce de diciembre"), (r"\b12 de diciembre\b", "doce de diciembre"), (r"\b11 de diciembre\b", "once de diciembre"),
    (r"\b17 (?=veces|estados)", "diecisiete "), (r"\bBusiness Premium\b", "Bísnes Prímium"), (r"\b(30|90) días\b", lambda m: {"30": "treinta", "90": "noventa"}[m[1]] + " días"),
    (r"\bVellum\b", "Vélum"), (r"\b20 millones\b", "veinte millones"), (r"\b80 millones\b", "ochenta millones"), (r"\bde 1985\b", "de mil novecientos ochenta y cinco"),
    (r"\b1859\b", "mil ochocientos cincuenta y nueve"), (r"\bBernhard Riemann\b", "Bérnjard Ríman"), (r"\bRiemann\b", "Ríman"), (r"\babc\b", "a be ce"),
    (r"\bMichael Rubinstein\b", "Máikol Rúbinstain"), (r"\bWaterloo\b", "Uóterlu"), (r"1\.083", "mil ochenta y tres"), (r"\bAbhishek Saha\b", "Abishék Sája"),
    (r"\b150 páginas", "ciento cincuenta páginas"), (r"\bLevent Alpöge\b", "Levént Alpégue"), (r"\bInstituto Clay\b", "Instituto Cléi"),
    (r"\bSocRadar\b", "Sok Réidar"), (r"\bMaryland\b", "Mériland"), (r"10 %", "diez por ciento"),
    (r"\bLee Sedol\b", "Li Sedól"), (r"\bAlphaGo Master\b", "Álfa Go Máster"), (r"\bAlphaGo Zero\b", "Álfa Go Síro"), (r"\bAlphaGo\b", "Álfa Go"),
    (r"\bAlphaFold Kinome\b", "Álfa Fold Kinóum"), (r"\bAlphaFold tres\b", "Álfa Fold tres"), (r"\bAlphaFold\b", "Álfa Fold"), (r"\bDeepMind\b", "Dip Máind"),
    (r"\bDemis Hassabis\b", "Démis Jasábis"), (r"\bJohn Jumper\b", "Yon Yámper"), (r"\bFan Hui\b", "Fan Juéi"), (r"\bDeep Blue\b", "Dip Blu"),
    (r"\bKe Jie\b", "Ke Yié"), (r"\bYonhap\b", "Iónjap"), (r"\bHanDol\b", "Jan Dól"), (r"\bNew York Times\b", "Niu York Táims"),
    (r"\bMinkyu Shin\b", "Mínkiu Shin"), (r"\bKellin Pelrine\b", "Kélin Pelráin"), (r"\bPelrine\b", "Pelráin"), (r"\bKataGo\b", "Káta Go"),
    (r"\bFAR AI\b", "Far Ei Ai"), (r"\bLeela Zero\b", "Líla Síro"), (r"\bUNICEF\b", "Únisef"), (r"\bMaster\b", "Máster"), (r"\bGu Li\b", "Gu Lí"),
    (r"\bGPT-6\.2\b", "yi pi ti seis punto dos"), (r"\bEastbourne\b", "Ístborn"), (r"\bThe Beacon\b", "Di Bícon"),
    (r"\bDoor to the North\b", "Dor tu di Nórz"), (r"\bDaily Mail\b", "Déili Méil"), (r"\bTikTok\b", "Tik Tok"), (r"\bFacebook\b", "Féisbuk"),
    (r"\bGeulhangari\b", "Gulhangári"), (r"\bMunhakdongne\b", "Munjak Dongné"), (r"\bKim Ju-heon\b", "Kim Yu Jon"),
    (r"\bHankyoreh\b", "Jankioré"), (r"\bKorea Herald\b", "Coréa Jérald"), (r"\bKorea Times\b", "Coréa Táims"), (r"\bColin Woodard\b", "Cólin Gúdard"),
    (r"\bSimon Willison\b", "Sáimon Uílison"), (r"\bAndroid Authority\b", "Ándroid Ozóriti"), (r"\bJustin Bleuel\b", "Yástin Blúel"),
    (r"\bMichelle Renaud\b", "Mishél Renó"), (r"\bInstagram\b", "Ínstagram"), (r"\bAlona Poplavsky\b", "Alóna Popláfski"),
    (r"\bRoni Eichel\b", "Róni Éijel"), (r"\bEichel\b", "Éijel"), (r"\bShaare Zedek\b", "Shaaré Tsédek"), (r"\bThe Independent\b", "Di Indipéndent"),
    (r"\bACV\b", "a ce ve"), (r"\ben X\b", "en equis"), (r"\bchatbot\b", "chátbot"), (r"\bReddit\b", "Rédit"), (r"\b2025\b", "dos mil veinticinco"),
    (r"\bPapá Noel\b", "Papá Noél"), (r"\bA\.\"", "A"),
    (r"\bKoblischke\b", "Koblíshke"), (r"\bTESS\b", "Tes"), (r"\bNASA\b", "Nása"), (r"\bPlaneta 9\b", "Planeta Nueve"),
    (r"25\.000 trayectorias", "veinticinco mil trayectorias"), (r"de 700 a 900", "de setecientos a novecientos"), (r"\b2019\b", "dos mil diecinueve"),
    (r"\bGolden Gate\b", "Góulden Guéit"), (r"\bClaude 3 Sonnet\b", "Clod tres Sónet"), (r"\bClaude 3\.5 Haiku\b", "Clod tres punto cinco Jáiku"),
    (r"\bClaude Opus 4\.1\b", "Clod Óupus cuatro punto uno"), (r"\bOpus 4 y 4\.1\b", "Óupus cuatro y cuatro punto uno"),
    (r"\bMichael Jordan\b", "Máikol Yórdan"), (r"\bMichael Batkin\b", "Máikol Bátkin"), (r"\bgrab it\b", "gráb it"),
    (r"\brabbit\b", "rábit"), (r"\bhabit\b", "jábit"), (r"\bgreen\b", "grin"), (r"\bDallas\b", "Dálas"), (r"\bAustin\b", "Óstin"),
    (r"\b36 más 59\b", "treinta y seis más cincuenta y nueve"), (r"\ba 95\b", "a noventa y cinco"), (r"\b1906\b", "mil novecientos seis"),
    (r"\b3 de diciembre\b", "tres de diciembre"), (r"\bMythos 5\.2\b", "Mítos cinco punto dos"), (r"\bAlcatraz\b", "Alcatrás"),
    (r"20 %", "veinte por ciento"),
    (r"20\.992", "veinte mil novecientos noventa y dos"), (r"1\.265", "mil doscientos sesenta y cinco"),
    (r"142\.393", "ciento cuarenta y dos mil trescientos noventa y tres"), (r"160 %", "ciento sesenta por ciento"),
    (r"\b100 despidos", "cien despidos"), (r"\b28 se\b", "veintiocho se"), (r"\b2025\b", "dos mil veinticinco"),
    (r"\bChallenger\b", "Chálenyer"),
    (r"\bGPT-6\b", "yi pi ti seis"), (r"1,1 billones", "uno coma un billones"), (r"55\.000 millones", "cincuenta y cinco mil millones"),
    (r"\bKimi K3\.1 Pro\b", "Kími ka tres punto uno Pro"), (r"1 dólar con 41 centavos", "un dólar con cuarenta y un centavos"),
    (r"\bARC-AGI-3\b", "Arc ei yi ai tres"), (r"\bARC-AGI\b", "Arc ei yi ai"), (r"\bARC Prize\b", "Arc Práis"),
    (r"François Chollet", "Fransuá Sholé"), (r"91,25 %", "noventa y uno coma veinticinco por ciento"), (r"85 %", "ochenta y cinco por ciento"),
    (r"3\.500", "tres mil quinientos"), (r"275\.000", "doscientos setenta y cinco mil"), (r"700\.000", "setecientos mil"),
    (r"\b2024\b", "dos mil veinticuatro"), (r"\b2026\b", "dos mil veintiséis"), (r"\b2027\b", "dos mil veintisiete"), (r"\b2029\b", "dos mil veintinueve"),
    (r"\b2030\b", "dos mil treinta"), (r"\b2031\b", "dos mil treinta y uno"), (r"Yi-Chia Chen", "Yi Chia Chen"), (r"\bFields Model\b", "Filds Módel"),
    (r"\bJournal\b(?=[ ,.])", "Yérnal"), (r"50\.000 millones", "cincuenta mil millones"), (r"20 %", "veinte por ciento"), (r"\b5 %", "cinco por ciento"),
    (r"en 121\b", "en ciento veintiuno"), (r"3\.000 millones", "tres mil millones"), (r"\bSarah Friar\b", "Séra Fráiar"), (r"\bFriar\b", "Fráiar"),
    (r"\bSoftBank\b", "Sóft Bank"), (r"\bDario Amodei\b", "Dário Amodéi"), (r"60 a 90 días", "sesenta a noventa días"), (r"\bNSA\b", "ene ese a"),
    (r"\bCISA\b", "Sísa"), (r"\bOracle\b", "Órakol"), (r"\b1 de diciembre\b", "primero de diciembre"), (r"\b3 de diciembre\b", "tres de diciembre"),
    (r"\b4 de diciembre\b", "cuatro de diciembre"), (r"\b10 de noviembre\b", "diez de noviembre"), (r"\b14 minutos\b", "catorce minutos"),
    (r"\bErgo\b", "Érgo"), (r"\bpesos abiertos\b", "pesos abiertos"),
    (r"\bIlya Sutskever\b", "Ília Sútskever"), (r"\bSutskever\b", "Sútskever"), (r"\bGreg Brockman\b", "Greg Brókman"), (r"\bBrockman\b", "Brókman"),
    (r"\bHelen Toner\b", "Jélen Tóuner"), (r"\bToner\b", "Tóuner"), (r"\bTasha McCauley\b", "Tásha Macóli"), (r"\bMcCauley\b", "Macóli"),
    (r"\bAdam D'Angelo\b", "Ádam Dányelo"), (r"\bD'Angelo\b", "Dányelo"), (r"\bQuora\b", "Cuóra"), (r"\bUBS\b", "u be ese"),
    (r"\bGoogle Meet\b", "Gúgol Mit"), (r"\bEmmett Shear\b", "Émet Shíer"), (r"\bTwitch\b", "Tuích"), (r"\bSatya Nadella\b", "Sátia Nadéla"),
    (r"\bBret Taylor\b", "Bret Téilor"), (r"\bSalesforce\b", "Séilsfors"), (r"\bLarry Summers\b", "Lári Sámers"), (r"\bWilmerHale\b", "Uílmer Jéil"),
    (r"\bTED\b", "Ted"), (r"\bTwitter\b", "Tuíter"), (r"\bSafe Superintelligence\b", "Séif Superintélijens"), (r"\bThinking Machines Lab\b", "Zínkin Mashíns Lab"),
    (r"\bLuca Guadagnino\b", "Lúca Guadañíno"), (r"\bAndrew Garfield\b", "Ándru Gárfild"), (r"\bYura Borisov\b", "Iúra Borísov"),
    (r"\bMonica Barbaro\b", "Mónica Barbáro"), (r"\bHollywood\b", "Jólibud"), (r"\bSam\b", "Sam"),
    (r"\bShellBench\b", "Shel bench"), (r"\bOpenClaw Foundation\b", "Oupen Clo Faundéishon"), (r"\bRed Hat\b", "Red Jat"),
    (r"\bBerkeley\b", "Bérkli"), (r"\bParsewave\b", "Pars uéiv"), (r"\bKaggle\b", "Kágol"), (r"\bGoogle DeepMind\b", "Gúgol Dip Máind"),
    (r"\bGPT-6 Astra\b", "yi pi ti seis Ástra"), (r"\bJony Ive\b", "Yóni Áiv"), (r"\bde io\b", "de ai óu"),
    (r"Character\.AI", "Cáracter Ei Ai"), (r"\bSmirks and Pangs Acquisition\b", "Esmérks and Pángs Acuisíshon"),
    (r"\bDelaware\b", "Délauer"), (r"\bWashington D\.C\.", "Uáshinton di si"), (r"\bSupermicro\b", "Súper máicro"),
    (r"\bDell\b", "Del"), (r"\bagencia AP\b", "agencia a pe"), (r"\bSegún AP\b", "Según a pe"), (r"\bTrump\b", "Tramp"),
    (r"\bDisney\b", "Dísni"), (r"\bIP\b", "i pe"), (r"\bMeta\b", "Méta"), (r"\bHarvey Jones\b", "Járvei Yóuns"),
    (r"\bGoogle Brain\b", "Gúgol Bréin"), (r"\bNews 5 Cleveland\b", "Nius faiv Clívland"), (r"\bAkron\b", "Ácron"), (r"\bOhio\b", "Oájio"),
    (r"\bLeBron James\b", "Lebrón Yeims"), (r"\bLeBron\b", "Lebrón"), (r"\bBron\b", "Bron"), (r"\bNBA\b", "ene be a"),
    (r"\bPlayVision\b", "Pléi Víshon"), (r"\bPolymarket\b", "Polimárket"), (r"\bOsmo\b", "Ósmo"), (r"\bAlex Wiltschko\b", "Álex Uílchko"),
    (r"\bDEET\b", "dit"), (r"\bAvery Gilbert\b", "Éiveri Guílbert"), (r"\bAxios\b", "Áksios"), (r"\bJPMorgan Chase\b", "Yei Pi Mórgan Cheis"),
    (r"\bMorgan Stanley\b", "Mórgan Stánli"), (r"\bCitigroup\b", "Síti grup"), (r"\bBank of America\b", "Bank of Amérika"),
    (r"\bCharles Schwab\b", "Charls Shuab"), (r"\bCequence\b", "Síkuens"), (r"\bonline\b", "onláin"), (r"\bTidal\b", "Táidal"),
    (r"\bRobert Anderson\b", "Róbert Ánderson"), (r"\bSpotify\b", "Spótifai"), (r"\bDeezer\b", "Díser"), (r"\bspam\b", "espam"),
    (r"\bbásquetbol\b", "básquetbol"),
    (r"\bClaude 1\.3\b", "Clod uno punto tres"), (r"\bClaude 2\b", "Clod dos"), (r"\bLlama 2\b", "Lama dos"), (r"\bGPT-4o\b", "yi pi ti cuatro o"),
    (r"\bsycophancy\b", "sícofansi"), (r"\bStanford\b", "Stánford"), (r"\bReddit\b", "Rédit"), (r"\bMyra Cheng\b", "Máira Chéng"),
    (r"\bDan Jurafsky\b", "Dan Yuráfski"), (r"\bJurafsky\b", "Yuráfski"), (r"\bScience\b", "Sáiens"), (r"\binternet\b", "ínternet"),
    (r"\bZero Energy\b", "Síro Énergi"), (r"\bGPT-6\.2\b", "yi pi ti seis punto dos"), (r"\bMuse\b", "Miús"), (r"\bVera Rubin\b", "Vera Rúbin"), (r"\bHopper\b", "Jóper"),
    (r"\bCodex\b", "Códex"), (r"\bAPI\b", "a pe i"), (r"\bRob Bonta\b", "Rob Bónta"), (r"\bBonta\b", "Bónta"), (r"\bRubyGems\b", "Rúbi Yems"),
    (r"\bWikimedia\b", "Uikimédia"), (r"\bWikipedia\b", "Uikipédia"), (r"\bhackearon\b", "jaquearon"), (r"\bhardware\b", "járduer"),
    (r"\bPolitico\b", "Polítiko"),
    (r"\bMalbear Labs\b", "Málbear Labs"), (r"\bDeepSeek Flash\b", "Dip Sik Flash"), (r"\bARTEX\b", "Ártex"), (r"\bHexstrike\b", "Jéks estráik"),
    (r"\bPentAGI\b", "Pent ei yi ai"), (r"\bkernels\b", "kérnels"), (r"\bMI355X\b", "eme i tres cincuenta y cinco equis"), (r"\bAMD\b", "a eme dé"),
    (r"\bMythos\b", "Mítos"), (r"\bROBOTERA\b", "Robotéra"), (r"\bShenzhen\b", "Shenyén"), (r"\bDongguan\b", "Dongguán"),
    (r"\bCNBC\b", "ce ene be ce"), (r"\bApollo Research\b", "Apólo Ríserch"), (r"\bApollo\b", "Apólo"), (r"\bGoodfire\b", "Gud fáier"),
    (r"\bTransluce\b", "Tránslus"),
    (r"\bGPT-5\b", "yi pi ti cinco"), (r"\bSteven Schwartz\b", "Stíven Shuórts"), (r"\bSchwartz\b", "Shuórts"),
    (r"\bKevin Castel\b", "Kévin Castél"), (r"\bDamien Charlotin\b", "Damián Sharlotán"), (r"\bAir Canada\b", "Er Cánada"),
    (r"\bDeloitte\b", "Deloít"), (r"\bChris Rudge\b", "Kris Rach"), (r"\bAdam Kalai\b", "Ádam Kalái"), (r"\bKalai\b", "Kalái"),
    (r"\bDeepSeek\b", "Dip Sik"), (r"\bLlama\b", "Lama"), (r"\bAlbert Einstein\b", "Álbert Áinstain"), (r"\bbenchmarks\b", "bénchmarks"),
    (r"\bchatbots\b", "chátbots"), (r"\bchatbot\b", "chátbot"), (r"\bSídney\b", "Sídnei"), (r"\bAvianca\b", "Aviánca"),
    (r"\bNVIDIA\b", "Envidia"), (r"\bJensen Huang\b", "Yénsen Juang"), (r"\bHuang\b", "Juang"), (r"\bColette Kress\b", "Colét Kres"),
    (r"\bHarvey Jones\b", "Járvei Yóuns"), (r"\bTSMC\b", "te ese eme ce"), (r"\bFable 5\.2\b", "Féibol cinco punto dos"),
    (r"\bMythos 5\.2\b", "Mítos cinco punto dos"), (r"\bOpus 5\.5\b", "Óupus cinco punto cinco"), (r"\bGemini 4 Carbon\b", "Yémini cuatro Cárbon"),
    (r"\bGemini 4 Argon\b", "Yémini cuatro Árgon"), (r"\bAl Jazeera\b", "Al Yasira"), (r"\bTechCrunch\b", "Tec Cranch"),
    (r"\bWall Street\b(?! Journal)", "Guol Strit"), (r"\btokens\b", "tóquens"), (r"\btoken\b", "tóquen"), (r"\bCisco\b", "Sísco"),
    (r"\bMicrosoft\b", "Máicrosoft"), (r"\bApple\b", "Ápol"),
    (r"Builder\.ai", "Bílder Ei Ai"), (r"Engineer\.ai", "Inyiníer Ei Ai"), (r"Sachin Dev Duggal", "Sáchin Dev Dúgal"), (r"\bDuggal\b", "Dúgal"),
    (r"\bWall Street Journal\b", "Guol Strit Yérnal"), (r"\bQatar\b", "Catar"), (r"\bFast Company\b", "Fast Cómpani"), (r"\bEY\b", "i guai"),
    (r"\bManpreet Ratia\b", "Mánprit Rátia"), (r"\bRatia\b", "Rátia"), (r"\bFinancial Times\b", "Fainánshal Taims"), (r"\bViola Credit\b", "Viola Crédit"),
    (r"\bLinkedIn\b", "Linkedín"), (r"\bred social X\b", "red social equis"), (r"\bapps\b", "aps"), (r"\bapp\b", "ap"),
    (r"\bstartups\b", "estártaps"), (r"\bstartup\b", "estártap"), (r"\bmarketing\b", "márketing"), (r"\bGPT\b", "yi pi ti"),
    (r"\bVietnam\b", "Vietnám"), (r"\bbot\b", "bot"),
    (r"0,33 vatios", "cero coma treinta y tres vatios"), (r"0,002 mililitros", "cero coma cero cero dos mililitros"), (r"\b15 segundos", "quince segundos"),
    (r"\bOpenAI\b", "Oupen Ei Ai"), (r"\bChatGPT\b", "Chat yi pi ti"),
    (r"\bIA\b", "i a"), (r"\bWhatsApp\b", "Guatsap"), (r"\bUber\b", "Úber"),
    (r"Siemiatkowski", "Shemiatkovski"), (r"Gergely Orosz", "Guérguei Orosh"),
    (r"\bBloomberg\b", "Blúmberg"), (r"\bCEO\b", "director general"),
    (r"\bWashington Post\b", "Guáshinton Post"), (r"\bRiverside\b", "Ríversaid"),
    (r"\bEpoch AI\b", "Épok Ei Ai"), (r"\bAltman\b", "Áltman"), (r"\bGemini\b", "Yémini"),
    (r"\bMIT Technology Review\b", "Em Ai Ti Teknólogi Riviú"), (r"\bGPT-4\b", "yi pi ti cuatro"),
    (r"\bShaolei Ren\b", "Shaolei Ren"), (r"\bstreaming\b", "estríming"), (r"\bGoogle\b", "Gúgol"),
    (r"\bHugging Face\b", "Jáguin Feis"), (r"\bExploitGym\b", "Éksploit Yim"), (r"\bGPT-5\.6 Sol\b", "yi pi ti cinco punto seis Sol"),
    (r"\bBlack Hat\b", "Blak Jat"), (r"\bWired\b", "Guáired"), (r"\bReuters\b", "Róiters"), (r"\bEric Wallace\b", "Érik Guólas"),
    (r"\bWallace\b", "Guólas"), (r"\bMichael Dalton\b", "Máikol Dálton"), (r"\bDalton\b", "Dálton"), (r"\bClem Delangue\b", "Clem Delang"),
    (r"\bGLM 5\.2\b", "ye ele eme cinco punto dos"), (r"\bMETR\b", "Míter"), (r"\bRedwood Research\b", "Réduud Ríserch"),
    (r"\bsoftware\b", "sóftuer"), (r"\bhackear\b", "jaquear"), (r"\bhackers\b", "jákers"), (r"\bhackeo\b", "jaqueo"),
    (r"\bLas Vegas\b", "Las Végas"), (r"\bUnited Airlines\b", "Iunáited Érlains"), (r"\bUnited\b", "Iunáited"),
    (r"\b1986\b", "mil novecientos ochenta y seis"), (r"15\.000 millones", "quince mil millones"), (r"\b44\b", "cuarenta y cuatro"),
    (r"\b96\b", "noventa y seis"), (r"\b78\b", "setenta y ocho"), (r"\b3D\b", "tres dé"), (r"\bClaude\b", "Clod"), (r"\bAnthropic\b", "Antrópic"),
    (r"35\.578", "treinta y cinco mil quinientas setenta y ocho"), (r"\b594\b", "quinientos noventa y cuatro"), (r"\b24\b", "veinticuatro"),
    (r"\bGrok Build\b", "Grok Bild"), (r"\bClaroc\b", "Clárok"),
    (r"\bArup\b", "Árup"), (r"\bHong Kong\b", "Jong Kong"), (r"\bfintech\b", "fíntek"), (r"\bMassachusetts\b", "Masachúsets"),
    (r"\bRhode Island\b", "Róud Áilan"), (r"\bFerrari\b", "Ferrári"),
    (r"\bWPP\b", "dóble ve pe pe"), (r"\bTeams\b", "Tíms"), (r"\bYouTube\b", "Yutúb"), (r"\bFBI\b", "efe be i"),
    (r"1,8 billones", "uno coma ocho billones"), (r"\b83 dólares", "ochenta y tres dólares"), (r"34 %", "treinta y cuatro por ciento"),
    (r"17 %", "diecisiete por ciento"), (r"80\.000 millones", "ochenta mil millones"), (r"33\.000 millones", "treinta y tres mil millones"),
    (r"1\.300 millones", "mil trescientos millones"), (r"\bNasdaq\b", "Násdak"), (r"\bSpaceX\b", "Spéis Ex"), (r"\bprospecto\b", "prospecto"),
    (r"\bMeredith Whittaker\b", "Méredith Uítaker"), (r"\bWhittaker\b", "Uítaker"), (r"\bSignal\b", "Sígnal"),
    (r"\bRecall\b", "Ricól"), (r"\biPhone\b", "áifon"), (r"\bAndroid\b", "Ándroid"), (r"\bWindows\b", "Uíndous"),
    (r"\bSiri\b", "Síri"), (r"\b20 de noviembre\b", "veinte de noviembre"),
    (r"\bAdaspace\b", "Ada Spéis"), (r"Qwen3-32B", "Kuén tres, treinta y dos be"), (r"\bAlibaba\b", "Alibába"), (r"\bFCC\b", "efe ce ce"),
    (r"\bAmazon\b", "Ámason"), (r"45 minutos y 33 segundos", "cuarenta y cinco minutos y treinta y tres segundos"), (r"2\.800", "dos mil ochocientos"),
    (r"hasta 1 millón", "hasta un millón"), (r"tiene 7 años", "tiene siete años"), (r"\bLibra\b", "Líbra"),
    (r"\bKumma\b", "Cúma"), (r"\bFoloToy\b", "Fólo Tói"), (r"\bPIRG\b", "Perg"), (r"\bCurio\b", "Kiúrio"), (r"\bGrok\b", "Grok"),
    (r"\bElon Musk\b", "Ílon Mask"), (r"\bMiko 3\b", "Míko tres"), (r"\bMiko\b", "Míko"), (r"\bMistral\b", "Mistrál"), (r"\bHugo Wu\b", "Júgo Wu"),
    (r"\bMattel\b", "Matél"), (r"\bHello Barbie\b", "Jelóu Bárbi"), (r"\bBarbie\b", "Bárbi"), (r"\bMy Friend Cayla\b", "Mái Frend Cáila"),
    (r"\bBluetooth\b", "Blutús"), (r"\bHot Wheels\b", "Jot Uíls"), (r"\bMarsha Blackburn\b", "Másha Blákbern"), (r"\bRichard Blumenthal\b", "Ríchard Blúmental"),
    (r"\bCommon Sense Media\b", "Cómon Sens Mídia"), (r"\bAndrew Gounardes\b", "Ándru Gunárdes"), (r"\bKathy Hochul\b", "Káthi Jókol"),
    (r"\bGPT-4o\b", "yi pi ti cuatro o"),
    (r"\bPython\b", "Páiton"), (r"\bRust\b", "Rast"), (r"98 %", "noventa y ocho por ciento"), (r"70 %", "setenta por ciento"),
    (r"80 %", "ochenta por ciento"), (r"más de 100 ", "más de cien "), (r"abril de 2026", "abril de dos mil veintiséis"),
    (r"\bPeter Shor\b", "Píter Shor"), (r"\bML-KEM\b", "eme ele kem"), (r"\bML-DSA\b", "eme ele de ese a"), (r"\bRSA\b", "erre ese a"),
    (r"\bNIST\b", "nist"), (r"\bCloudflare\b", "Cláud fler"), (r"\bChrome\b", "Króum"), (r"\bLean\b", "Lin"), (r"\bHAWK\b", "Jok"),
    (r"\bClaude Mythos Preview\b", "Clod Mítos Príviu"), (r"\bYilei Chen\b", "Yiléi Chen"), (r"\bMIT\b", "em ai ti"), (r"\bIBM\b", "i be eme"),
    (r"\bPreview\b", "Príviu"), (r"\bpost-cuántic", "post cuántic"),
    (r"\bBBC\b", "be be ce"), (r"\bWilly Wonka\b", "Uíli Uónka"), (r"\bGlasgow\b", "Glásgou"), (r"\bIllinois\b", "Ilinói"),
    (r"\bUS Steel\b", "Iu Es Stil"), (r"\bNancy Rosenstengel\b", "Nánsi Róusensténguel"), (r"\bDonald Knuth\b", "Dónald Kanúz"), (r"\bKnuth\b", "Kanúz"),
    (r"\bNamyangju\b", "Namyángyu"), (r"\bNuance Labs\b", "Niúans Labs"), (r"\bSeattle\b", "Siátel"), (r"\bCourtney Goffney\b", "Córtni Gófni"),
    (r"\bOxford\b", "Óxford"), (r"\bslopaganda\b", "eslopagánda"), (r"\b1968\b", "mil novecientos sesenta y ocho"), (r"\ben 2024\b", "en dos mil veinticuatro"),
    (r"\bEn 2023\b", "En dos mil veintitrés"), (r"\baño 2026\b", "año dos mil veintiséis"), (r"\b25 de noviembre\b", "veinticinco de noviembre"),
    (r"\b30 de noviembre\b", "treinta de noviembre"), (r"\b9 de noviembre\b", "nueve de noviembre"), (r"\b2 de diciembre\b", "dos de diciembre"),
    (r"\bhexadecimal\b", "exadecimal"), (r"\bsheriff\b", "chérif"),
    (r"\b9to5Mac\b", "Náin tu fáiv Mak"), (r"\bKate Jones\b", "Kéit Yóuns"),
    (r"\bMo Abdelhamid\b", "Mo Abdeljamíd"), (r"\bPercepta\b", "Persépta"), (r"\bIntelligence\b", "Intélijens"), (r"\bRiley Walz\b", "Ráili Uóls"),
    (r"\bWalz\b", "Uóls"), (r"\bNewlane\b", "Niuléin"), (r"\bUtah\b", "Iúta"), (r"\bGoLabs\b", "Go Labs"), (r"\bPIRG\b", "Perg"),
    (r"\bWalmart\b", "Uólmart"), (r"\bMacy's\b", "Méisis"), (r"\beBay\b", "Íbei"), (r"\bMattel\b", "Matél"), (r"\bGuinness\b", "Guínes"),
    (r"\bBronx\b", "Bronks"), (r"\bSan Francisco\b", "San Francisco"),
    (r"\bthe cat is sleeping on the sofa because it is tired\b", "de cat is slíping on de sóufa bicós it is táierd"),
    (r"s t, r a w y berry", "ese te, erre a doble ve, y béri"), (r"\bla palabra the\b", "la palabra de"),
    (r"\bstrawberry\b", "stróberi"), (r"\bStrawberry\b", "Stróberi"), (r"\bberry\b", "béri"), (r"\bGPT-3\b", "yi pi ti tres"), (r"\bGPT-2\b", "yi pi ti dos"),
    (r"\bo1\b", "o uno"), (r"\bPhilip Gage\b", "Fílip Guéich"), (r"\bSolidGoldMagikarp\b", "Sólid Góuld Mágicarp"), (r"\bdistribute\b", "distribiút"),
    (r"\bJessica Rumbelow\b", "Yésica Rámbelou"), (r"\bMatthew Watkins\b", "Mátiu Uótkins"), (r"\bByte Latent Transformer\b", "Báit Léitent Transfórmer"),
    (r"\bbytes?\b", "báits"), (r"\bClaude\b", "Clod"), (r"\bLego\b", "Légo"), (r"\bresa\b", "resa"),
    (r"«|»|\"", ""),
    (r"\bAstra\b", "Ástra"),
]

def tts_text(s):
    for a, b in PRON:
        s = re.sub(a, b, s)
    return s

def parse():
    txt = open(GUION, encoding="utf-8").read().split("---", 1)[1]
    sections = re.split(r"^## ", txt, flags=re.M)[1:]
    out = []
    for si, sec in enumerate(sections):
        lines = sec.splitlines()
        title = lines[0]
        paras = [p.strip() for p in "\n".join(lines[1:]).split("\n\n") if p.strip()]
        for pi, p in enumerate(paras):
            sents = re.split(r"(?<=[.?!])\s+(?=[A-ZÁÉÍÓÚÑ¿¡\"«0-9])", p)
            for s in sents:
                if s.strip():
                    out.append({"sec": si, "sec_title": title, "para": pi, "text": s.strip()})
    return out

def main():
    k = Kokoro("/home/claude/models/kokoro-v1.0.onnx", "/home/claude/models/voices-v1.0.bin")
    items = parse()
    audio = []
    t = 0.4
    audio.append(np.zeros(int(0.4 * SR), dtype=np.float32))
    prev = None
    for i, it in enumerate(items):
        if prev is not None:
            gap = GAP_SECT if it["sec"] != prev["sec"] else (GAP_PARA if it["para"] != prev["para"] else GAP_SENT)
            gap += PAUSAS.get(i - 1, 0)
            audio.append(np.zeros(int(gap * SR), dtype=np.float32)); t += gap
        s, sr = k.create(tts_text(it["text"]), voice=VOICE, speed=SPEED, lang="es")
        s = s.astype(np.float32)
        # recorte de silencios en los bordes
        nz = np.where(np.abs(s) > 0.01)[0]
        if len(nz):
            s = s[max(0, nz[0] - 240): nz[-1] + 1200]
        it["start"] = round(t, 3); t += len(s) / SR; it["end"] = round(t, 3)
        audio.append(s)
        prev = it
        print(f"{i:3d} {it['start']:7.2f}-{it['end']:7.2f} {it['text'][:60]}", flush=True)
    audio.append(np.zeros(int(1.5 * SR), dtype=np.float32)); t += 1.5
    a = np.concatenate(audio)
    a = a / max(1e-6, np.abs(a).max()) * 0.89
    sf.write(f"narracion_{VOICE}.wav", a, SR)
    json.dump({"voice": VOICE, "duration": round(t, 3), "items": items},
              open(f"timeline_{VOICE}.json", "w"), ensure_ascii=False, indent=1)
    print("TOTAL", t)

if __name__ == "__main__":
    main()
