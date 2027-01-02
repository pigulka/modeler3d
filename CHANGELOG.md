# FIX07.164

- Pływający „Mój pasek” nie zmienia liczby ani pozycji przycisków po zaznaczeniu bryły: niedostępne przyciski są wyszarzone, a nie ukryte.
- Strona: przycisk „Pobierz ZIP” działa (wskazywał usunięty plik wersji 91, teraz prowadzi do aktualnego ZIP-a).

# FIX07.163

- Wstążka nie przebudowuje się po zaznaczeniu bryły: przyciski niedostępne dla zaznaczenia są wyszarzone zamiast ukryte, więc wysokość paska i pozycje przycisków są takie same bez zaznaczenia, z 1 i z 2 bryłami. „Mój pasek” zawsze ma te same przyciski w tej samej kolejności.
- Zakładka „Teraz…” ma stałą szerokość.
- Włączone przyciski mają czytelne podpisy w ciemnym motywie.

# FIX07.162

- Przycisk pełnego ekranu ma ikonę jak w oknach Windows (☐ / ❐) i stoi przy przyciskach widoków na dole, więc nie ściska logo na górnym pasku. Gdy napis logo jest ukryty, numer wersji nie wychodzi poza okno.
- „Wydrąż” od razu po wybraniu zbyt gęstej bryły (ponad 2000 trójkątów) pokazuje komunikat o rozgrupowaniu i ma wyłączony przycisk.

# FIX07.161

- Historia projektu pokazuje „Bryła złożona” zamiast wewnętrznej nazwy „bakedNN”.
- Po wpisaniu wymiaru, przez który bryła wykracza poza stół, pojawia się ostrzeżenie z rozmiarem stołu.
- Nowy przycisk „Pełny ekran” na górnym pasku (jak F11).
- Pasek przekroju przeniesiony na dół, w prawy dolny róg nad ikonami widoku.
- „Wydrąż” nie liczy brył o ponad 2000 trójkątów (zawieszało kartę na kilka minut) – pokazuje komunikat, by rozgrupować i wydrążyć samą część.

# FIX07.160

- „Przesuń otwór na wylot” wydłuża też otwór niższy niż bryła (o 1 mm z każdej strony), więc nie powstaje zamknięta pustka ani dodatkowy fragment.

# FIX07.159

- Ctrl+D ustawia kopię obok oryginału na wolnym miejscu (wcześniej +5 mm na oryginale). Rura i kolano trafiają na wolne miejsce stołu. Komunikaty przy cichych korektach: wymiar poniżej 0,1 mm, promień kolana zwiększony do minimum, szyk z 0 kopii („Podaj co najmniej 1 kopię”). Odpięty „Mój pasek” bez zapisanej pozycji stoi pod wstążką na środku (nie na prawym panelu), a poniżej 768 px szerokości zawsze jest zadokowany.

# FIX07.158

- Grupuj / Ctrl+G z otworem, który nic nie przecina: okno z wyborem „Przesuń otwór na wylot” (ustawia otwór w połowie wysokości bryły), „Zgrupuj mimo to” albo „Anuluj”. Przycisk Wytnij działa jak dotąd.

# FIX07.157

- Grupuj / Ctrl+G: gdy otwór nie przecina bryły (tylko ją dotyka), komunikat po grupowaniu mówi o tym zamiast samego „Zgrupowano”. Delete nie usuwa brył z kłódką (komunikat; reszta zaznaczenia jest usuwana).

# FIX07.156

- Parametry projektu: zaznaczona bryła ma tę samą nazwę i numer co w drzewie elementów (wcześniej numeracja różniła się, więc łatwo było zmienić wymiar nie tej bryły).

# FIX07.155

- Kula: ptaszek „Zachowaj proporcje” włączony domyślnie (odznacz, by zrobić elipsoidę). Po „Cofnij” nie wraca stare zaznaczenie (Delete usuwał inną bryłę). Obudowa szczelna: części leżą obok siebie jak w podglądzie (wcześniej nakładały się). „Tekst 3D” staje na stole. Komunikat kolizji pisze „Bryła złożona” zamiast „baked8”. Nieśmiertelnik: ramka 1,4 mm (wcześniej cienka, 53 czerwone obszary). Karty „Rączka” i „Haczyk” znajdują się po słowie „uchwyt”.

# FIX07.154

- Panel właściwości: pola Położenie i Wymiary stoją zawsze w tym samym miejscu – blok Kolor i materiał przeniesiony pod Wymiary, więc przełączanie między bryłą a otworem nie przesuwa pól.

# FIX07.153

- Panel właściwości: po wpisaniu wymiaru Tab przechodzi do następnego pola (wcześniej fokus uciekał), klik w pole zaznacza całą liczbę, panel nie skacze po zmianie wartości. Stawianie kształtu w widoku z boku (np. Przód) ląduje przy środku stołu zamiast daleko od niego.

# FIX07.152

- Odcinanie od podstawy: w „Cięciu pod kątem” nowe pole „Poziomo, od dołu bryły [mm]” (wpisujesz np. 5 i „Tnij tu”) oraz wybór, co zostaje po cięciu – obie części, tylko górna albo tylko dolna; pozostała część staje płasko na stole. W Toczeniu nowe pole „Odetnij dół profilu od wysokości [mm]”.

# FIX07.151

- Kreatory (m.in. podstawka pod kubek, organizer, haczyk, półka, nieśmiertelnik): wartość wpisana z jednostką, np. „90 mm”, jest przyjmowana – wcześniej pojawiał się mylący komunikat „wpisz od 50 do 200 mm”. (Poprawka z nocnego cyklu.)

# FIX07.150

- „Nowy” → „Zachowaj obecny model na stole”: po zatwierdzeniu znów otwiera się okno startowe z kreatorami i gotowymi kształtami (model zostaje na stole, okno znika po wybraniu kafelka).

# FIX07.149

- „Nowy” w menu Projekt: okno ma teraz wybór „Co z obecnym modelem?” – wyczyść wszystko (domyślnie) albo zachowaj obecny model na stole (projekt dostaje nową nazwę). Kreator Toczenia: „Wyczyść” czyści też podgląd 3D na żywo.

# FIX07.148

- Naprawa: pasek „Wyczyścić podkład?” w kreatorze Toczenia po pokazaniu rozpychał okno (rysunek lądował w wąskiej kolumnie). Teraz leży w kolumnie rysunku i układ się nie zmienia.

# FIX07.147

- Toczenie: przy wyborze nowego kształtu lub „Wyczyść”, gdy wgrany jest podkład (zdjęcie), pojawia się pytanie „Wyczyścić podkład?” z przyciskami „Wyczyść podkład” i „Zostaw”.

# FIX07.146

- Toczenie nie tylko do szachów: nowe pole „Otwór osiowy” (podkładki, uszczelki, tuleje), nowe gotowe kształty (Podkładka, Uszczelka, Redukcja, Końcówka węża, Tuleja z kołnierzem), a dodatki do figur szachowych (głowa konia, korona, krzyż) są w zwiniętej sekcji, która otwiera się sama, gdy któryś jest włączony.

# FIX07.145

- Toczenie: „Odetnij górę zaznaczonej bryły od wysokości” – razem z „Profil z zaznaczonej bryły” dół figury (trzon i podstawa) dostaje profil do obrotu, a górna część oryginalnej bryły (korona, krzyż) powstaje jako osobny obiekt „… – góra”, leżący płasko do wydruku.

# FIX07.144

- Toczenie: „Korona z zębami na szczycie” (wysokość, liczba zębów, promień z profilu lub własny) – doklejona do bryły albo jako osobna część do wydruku; krzyż stawia się na koronie.

# FIX07.143

- Toczenie: krzyż jako osobna część do wydruku (z kołkiem, a w bryle powstaje otwór na kołek; edycja dwuklikiem zastępuje obie części) oraz suwak „Dokładność” sterowany liczbą punktów (6–190, skala logarytmiczna, etykieta pokazuje ich liczbę) – równomierna zmiana szczegółów.

# FIX07.142

- Toczenie: „Profil z zaznaczonej bryły” (przekrój przez oś gotowej figury → profil do obrotu), „Podziel segmenty” i limit 200 punktów na detale, opcja „Krzyż na szczycie” (np. król), suwak „Dokładność” (zamiast Uproszczenia; więcej = więcej punktów) – obrys automatyczny startuje z dużą dokładnością.

# FIX07.141

- Toczenie, podkład: przycisk „Usuń tło” (zamalowuje na biało tło, siatkę i cień, zostaje sama figura; „Przywróć tło” cofa) oraz odporniejszy „Obrysuj automatycznie” – kolorową figurę na szarym zdjęciu z wizualizacji rozpoznaje po barwie, dziury w środku sylwetki są wypełniane.

# FIX07.140

- Toczenie (szachy i inne figury): rysowanie bez trzymania myszy (klik – ruch – klik, Enter kończy, Esc anuluje), po wyborze przykładu i po rysunku od razu tryb edycji punktów, nowy rysunek zdejmuje głowę konia i wycięcie; podkład ze zdjęcia figury do obrysowania (przezroczystość, wysokość, położenie) oraz „Obrysuj automatycznie” – program sam wyznacza sylwetkę na jednolitym tle, a suwak Uproszczenie zmienia liczbę punktów.

# FIX07.139

- „Obudowa szczelna”: dwuklik na dowolnej jej części otwiera kreator z zapisanymi wymiarami; „Zaktualizuj” zastępuje wszystkie części nowymi, a dół zostaje w tym samym miejscu.

# FIX07.138

- „Haczyk / wieszak”: otwory na wkręty (na ścianie i pod blatem) mają teraz walcowe pogłębienie pod łeb plus stożek, więc łeb nie wystaje w kieszeń haka; wybrany wzór („Słuchawki”, „Klucze i drobiazgi”, „Torba albo plecak”) jest wyraźnie zaznaczony, dopóki wymiary się z nim zgadzają.

# FIX07.137

- „Obudowa szczelna” bliżej wzoru ze zdjęcia: szeroki rant w miejscu styku, mocniejsze zaokrąglenie narożników (9 mm), grubsze żebra na bokach i osobne klamry (płaskowniki) przypinane sworzniami do uszu korpusu i pokrywy – zamiast jednego sworznia przez oba uszy. Klamry i sworznie leżą w zestawie do druku przed obudową.

# FIX07.136

- „Toczenie”: w powiększonym oknie podgląd 3D gotowego modelu stoi teraz obok pola rysunku (po prawej, zawsze widoczny), a nie pod nim poza ekranem.

# FIX07.135

- Okna kreatorów „Toczenie”, „Półka ścienna” i „Obudowa szczelna” otwierają się teraz na prawie cały ekran (wcześniej reguła z szerokością 1120 px ignorowała „Powiększ”). Przycisk „Przywróć” wraca do zwykłego rozmiaru.

# FIX07.134

- Nowy „Kreator obudowy szczelnej” (na wzór zdjęcia): skrzynka z pokrywą na zawiasie ze sworzniem Ø3 lub Ø1,75, rowek na uszczelkę (sznur albo o-ring) z kołnierzem przy styku, 0–4 zaczepy z przodu zamykane sworzniami, żebra na ściankach bocznych i trzy gotowe rozmiary (100×70, 150×100, 200×140). Części do druku leżą obok siebie: dół, pokrywa (obrócona wierzchem do stołu) i sworznie. Jest kafelkiem „Obudowa szczelna” na ekranie startowym, w „Kreatorach”, w lewym panelu i w wyszukiwarce (Ctrl+K: „obudowa szczelna”, „wodoodporna skrzynka”). Pierwsza wersja: bez późniejszej edycji dwuklikiem – zmiany wymiarów przez ponowne utworzenie. Nie sprawdzono na drukarce (tolerancje zawiasu i zaczepów).

# FIX07.133

- Kreator „Toczenie”: pole rysunku profilu jest znacznie większe (domyślnie ok. 2/3 wysokości okna), nadal można je zmieniać uchwytem w rogu.

# FIX07.132

- Kreator „Toczenie”: drobne błędy profilu (przecięcia linii, styki, lekko ujemny promień) nie blokują już „Utwórz” – program poprawia je przy tworzeniu, a punkty zostają do dalszej poprawy. Pole rysunku zmienia wysokość (uchwyt w rogu) i przesuwa się prawym przyciskiem myszy lub Shift. Pod rysunkiem jest legenda: zielona kropka – początek profilu (dół), pomarańczowa – koniec (góra), biała – punkt do przeciągania, linia przerywana – oś obrotu, jasny cień – lustrzana druga połowa bryły.

# FIX07.131

- Kreator „Toczenie”: „Wyczyść” zdejmuje teraz głowę konia i wycięcie (wcześniej po narysowaniu własnego profilu zostawał konik). W trybie „Rysuj odręcznie” kursor jest ołówkiem. Okno kreatora większe: szersza lewa kolumna, wyższy rysunek profilu i podgląd 3D, wyższe pole punktów.

# FIX07.130

- Nowy „Kreator półki ściennej”: płytka z dwoma otworami na wkręty (ze stożkiem pod łeb) i półka. Podajesz szerokość, jak daleko wystaje od ściany i grubość; trzy gotowe ustawienia (na drobiazgi, na książki, na klucze); opcjonalnie ukośna podpora. Drukuje się leżąc na boku, bez podpór. Dwuklik na półce otwiera edycję. Jest kafelkiem „Półka ścienna” na ekranie startowym, w „Kreatorach”, w lewym panelu i w wyszukiwarce (Ctrl+K: „półka”, „półka na ścianę”, „półeczka na klucze”).
- Nie sprawdzono na drukarce (wytrzymałość; półka jest na lekkie przedmioty). Pomysł z nocnego cyklu 30.12.

# FIX07.129

- Kreator „Toczenie”: przycisk „Cofnij” i „Ponów” (także Ctrl+Z / Ctrl+Y) – cofa przesunięcia punktów, rysowanie, przykłady i zmiany pól. Nowa sekcja „Wycięcie z bryły”: zęby u góry (krenelaż, np. wieża szachowa), otwór poprzeczny i płaskie ścięcie z boku – wycina się z gotowej bryły obrotowej, profil zostaje bez zmian. Skoczek ma teraz głowę konia (grzywa, pysk, uszy) na toczonej podstawie; kierunek głowy ustawia pole „Kierunek głowy”.

# FIX07.128

- Kreator „Toczenie”: naprawiony rysunek profilu – wcześniej na szerokim oknie punkty i rysowana linia lądowały obok kursora (przesunięcie w bok); teraz trafiają dokładnie pod kursor. Pole rysunku jest większe i szersze, widok nie zmienia skali w trakcie rysowania (dopasowuje się tylko przy przykładach, „Dopasuj” i wpisaniu punktów), początek i koniec pociągnięcia blisko osi przyciągają się do osi, a domyślne uproszczenie daje gładszy profil.

# FIX07.127

- Kreator „Toczenie”: nowe figury szachowe – Król, Hetman i podstawa Skoczka (obok pionka, wieży i gońca). Edytor profilu ma zoom: kółko myszy przybliża i oddala w miejscu kursora, przyciski ＋ − i „Dopasuj”, przesuwanie widoku przez Shift+przeciąganie lub środkowy przycisk myszy; przy większym zbliżeniu punkty przyciągają się do drobniejszej siatki (0,25 i 0,1 mm), a siatka z opisem osi dopasowuje gęstość.

# FIX07.126

- Kreator „Toczenie”: nowy tryb „Rysuj odręcznie” w oknie kreatora – jednym pociągnięciem myszy lub palca rysujesz cały profil, a program upraszcza go do punktów (suwak „Uproszczenie”), które potem możesz dalej przeciągać. Przycisk „Wyczyść” zaczyna rysunek od nowa. Można rysować po obu stronach osi.

# FIX07.125

- Nowy kreator „Toczenie (bryła obrotowa)”: rysujesz profil (połowę przekroju) – klikasz, żeby dodać punkt, przeciągasz punkty, dwuklik usuwa – a program obraca go wokół osi o 360° lub mniej. Opcjonalna ścianka z otwarciem u góry i u dołu (wazony, lejki, dysze, kubki). Gotowe przykłady: pionek, wieża, goniec, wazon, lejek, kubek, dysza schodkowa, kula na stopce. Okno ma podgląd 3D na żywo z wymiarami i skalę w procentach. Kreator jest kafelkiem w „Kreatorach”, w lewym panelu i w wyszukiwarce Ctrl+K.

# FIX07.124

- Kreator haczyka, wersja „Na ścianę”: nowe pole „Liczba haczyków (listwa)” (1–6) – wieszak na klucze to jedna listwa z kilkoma haczykami (odstęp 15 mm), przykręcana wkrętami przy każdym haczyku. Wpisanie w wyszukiwarce „wieszak na klucze” od razu ustawia ścianę i 4 haczyki. Rozciąganie listwy zachowuje jej całkowitą długość; stare projekty wczytują się jako pojedynczy haczyk.

# FIX07.123

- Kreator haczyka, wersja „Nasuwany na blat”: opis pod podglądem i podpis rysunku wyjaśniają, jak hak się zakłada (od góry na krawędź blatu, trzyma się na docisk, bez wiercenia). Podobnie opisany jest wariant „Pod blatem”.

# FIX07.122

- Ekran startowy: nowy kafelek „Kreatory” otwiera galerię wszystkich kreatorów z wyszukiwarką.
- Kafelek „Nieśmiertelnik” wśród gotowych modeli. Naprawiono kartę „Nieśmiertelnik” w galerii kreatorów, która otwierała zły kreator (wyświetlacza).

# FIX07.121

- Wyszukiwarka (Ctrl+K): „schowek na karty pamięci”, „schowek na kredki”, „pojemnik na karty microSD” i „koszyk na baterie AA” prowadzą do kreatora organizera (wcześniej pusta lista). „Pudełko na baterie” nadal prowadzi do obudowy.
- Wyszukiwarka (Ctrl+K): „doniczka”, „kwietnik”, „miska / miseczka” prowadzą do bryły obrotowej z profilu.

# FIX07.120

- Organizer z przegródkami: dwa nowe gotowe zestawy – „Karty SD (6 leżących)” i „Karty microSD (12 sztuk)” – z przegródkami o wymiarach pasujących do kart. Kreator organizera znajdziesz też, wpisując w wyszukiwarce „karta SD” albo „microSD”.

# FIX07.119

- Nowy kreator „Nieśmiertelnik / zawieszka” (menu startowe → Dom i biurko, albo szukaj: nieśmiertelnik): płytka (prostokąt lub kapsuła) z uszkiem i otworem na kółko, wypukły napis w 1–2 liniach, opcjonalna ramka. Płytka i napis to dwie bryły w różnych kolorach, więc nadają się do druku wielokolorowego. Dwuklik na płytce otwiera edycję.

# FIX07.118

- Obudowa: po „Utwórz” program ostrzega, gdy ścianka jest cieńsza niż 1,2 mm (kruchy wydruk) albo obudowa ma ponad 400 mm (nie zmieści się na typowym stole drukarki). Wcześniej dostawałeś samo „Gotowe!”.

# FIX07.117

- Kontrola druku: naprawiony fałszywy czerwony X „Cienkie ścianki … najcieńsza 0 mm”. Program liczył kierunki pomiaru, a potem przestawiał kolejność trójkątów, więc pomiary trafiały w złe ścianki. Dotyczyło każdego modelu z gładkimi zaokrągleniami; stojak na telefon pokazywał 16–19% „cienkich” próbek, teraz 0.
- Stojak na telefon: wycięcie na kabel usuwa też zaokrąglenie przy listewce, żeby nie został cienki klin.
- Kreatory: klik w pole liczbowe zaznacza jego wartość, więc wpisana liczba ją zastępuje (wcześniej cyfra dopisywała się: 11 → 115).

# FIX07.116

- Obudowa: gdy wnętrze jest za małe na słupki (poniżej 22 mm), komunikat podpowiada, co zrobić: pokrywa z magnesami, „bez pokrywy” albo większe wnętrze.
- Wczytywanie projektu: jeśli jakaś bryła ma ponad 1000 mm, program ostrzega, żeby sprawdzić jednostki i rozmiar.
- Test futerału (stabilność), bez zmian w programie.

# FIX07.115

- Obudowa, „Napis na pokrywie” / „Ozdobnik”: po zatwierdzeniu pokrywa wraca na dotychczasowy układ („Do druku”, obok pudełka) zamiast zostawać ułożona na pudełku.
- Obudowa, „Zastosuj zmiany”: jedno „Cofnij” cofa teraz zmianę wymiarów (wcześniej pierwsze kliknięcie nic nie robiło).
- Wyszukiwarka (Ctrl+K): „powiększyć / zmniejszyć” prowadzi do „Rozciągnij”, „wazon / waza / butelka” do „Obudowa z profilu”, „klips / zaczep na kabel” do haczyka, „osłona” do pokrywy. „Powiększyć otwór” nadal wskazuje „Wymiary otworu”. Wygląd bez zmian.

# FIX07.114

- Wyszukiwarka (Ctrl+K): opis „hak / półka / pilot / wieszak na ścianę” prowadzi do mocowania i haczyka, a nie do „Wyciągnij ścianę”. Potoczne opisy nie dają już pustej listy: „zaokrąglić rogi (pudełka)” → Zaokrąglij, „skopiować” / „kilka kopii” → Duplikuj / Szyk, „dodać napis” → Tekst, „obrócić” → Obróć o kąt. Nazwy narzędzi („wyciągnij ścianę”, „szkic na ścianie”) działają jak dotąd. Wygląd bez zmian.

# FIX07.112

- Ikony widoku (przezroczystość/szkic, przekrój, wymiary, perspektywa) przeniesione z głównego paska do prawego dolnego rogu sceny. Działają tak samo, a ich stan (włączone/wyłączone) widać na ikonie. W panelu po prawej zniknęły przyciski „Ukryj korpus” i „Ukryj pokrywę” – to samo robią ikony oka na liście. Usunięte też długie opisy pod przyciskami „Edytuj parametry obudowy” i „Do druku / Rozsuń / Złóż”.

# FIX07.110

- Prosta obudowa z magnesami: po „Utwórz” komunikat podpowiada, ile magnesów kupić (8 szt., rozmiar jak w ustawieniach) i jak je wkleić (bieguny tak, by się przyciągały). Słupki na śruby i magnesy wykluczają się: włączenie jednego automatycznie wyłącza drugie i pokazuje o tym komunikat – dłużej widoczny niż zwykłe „Gotowe”.

# FIX07.109

- Prosta obudowa: nowe zamknięcie „Magnesy w narożnikach” (też w ustawieniach zaawansowanych: średnica i grubość magnesu, domyślnie 6 × 2 mm). Korpus i pokrywa dostają słupki z gniazdami, a pokrywa trzyma się na magnesach bez śrub.

# FIX07.108

- Nowy kreator „Rączka” (galeria kreatorów, szukajka: rączka / uchwyt): pałąk na dwóch nóżkach do szuflady lub drzwiczek, z otworami na wkręty, drukowany na płasko bez podpór. Rozmiary 64, 96 i 160 mm, edycja dwuklikiem.

# FIX07.107

- Wytnij / Grupuj: gdy wycinak (otwór) tylko dotyka bryły albo w ogóle na nią nie zachodzi, pokazuje się ostrzeżenie zamiast cichego „nic się nie stało”.

# FIX07.106

- Po „Utwórz” w kreatorach pojawia się małe okno „Gotowe”: nazwa, liczba części i wymiary oraz przyciski Zapisz do „Moje”, Eksport STL i Zamknij.

# FIX07.105

- Futerał na figurkę: nowa opcja „Wydrążenie pokrywy” – „Od spodu” zostawia ramkę i wypustki ze ścianką X mm (lżejsza pokrywa, wnętrze otwarte od strony pudełka), „W środku” robi zamkniętą pustkę. Ścianka wokół odcisku figurki zostaje.

# FIX07.104

- Zoom rolką: szybszy (ok. 15% na obrót zamiast 5%) i bliższy: zbliżenie do 1 mm od środka widoku (w rzucie ortogonalnym do 400×). Krok pojedynczego obrotu nadal ograniczony, więc widok nie przeskakuje między skrajnościami. (FIX07.103 nie był publikowany – jego zmiany zawiera ta wersja.)

# FIX07.103

- Poprawka zoomu rolką: jeden obrót rolki zmieniał powiększenie o kilka procent tylko przy standardowej myszy; przy większym kroku (ustawienia myszy, tryb liniowy) widok przeskakiwał od razu do skrajnych powiększeń. Teraz krok jest ograniczony (ok. 5% na obrót), zoom działa płynnie w rzucie perspektywicznym i ortogonalnym.

# FIX07.102

- Poprawka: zoom rolką myszy nie gubi już sceny. Kamera miała nieograniczone zbliżanie i oddalanie – po kilku obrotach rolką wchodziła w bryłę albo za daleką płaszczyznę rysowania i cała scena znikała (wracała po „domku” lub Ctrl+F5). Teraz zoom ma granice 3–3000 mm (rzut ortogonalny też).

# FIX07.101

- Futerał, „Wypust pokrywy”: tryb „Dopasowana” – górne X mm wkładu leży w pokrywie, a wypusty pokrywy wchodzą w otwory wkładu (odcisk). Wcześniej „pełny” dawał tylko płaski wypust, nieodróżnialny od konturu. „Kontur” to teraz kontur zewnętrzny.

# FIX07.100

- Futerał na figurkę: nowa opcja „Wypust pokrywy we wnęce” (brak / kontur / pełny) z wysokością i luzem – pokrywa „uszczelnia” wnękę wkładu. Przy pełnym korpusie wnęka sama się pogłębia o wysokość wypustu.
- Kontrola zamykania: gdy pokrywa zahacza o figurkę lub wkład, pojawia się przycisk „Wytnij miejsce w pokrywie automatycznie” (przełącza na pokrywę wydrążoną).

# FIX07.99

- Wyszukiwarka: opis „wieszak na klucze”, „haczyk na torbę / plecak / słuchawki” otwiera kreator haczyka od razu z ustawieniami dla tego przedmiotu (wcześniej zawsze były słuchawki). Pomysł i poprawka z nocnego cyklu 23.12. Bez zmiany wyglądu; ręczny wybór „Co wieszasz?” działa jak dotąd.

# FIX07.98

- Lewy panel: nowa kategoria „Kreatory” na liście kategorii kształtów (obok Podstawowe, Elektronika, Moje kształty…) z kafelkami wszystkich kreatorów i skrótem do galerii.

# FIX07.97

- Menu ☰: nowa pozycja „Kreatory ›” z listą wszystkich kreatorów (obudowa, skrzynka, futerał, organizer, panel, PCB, wyświetlacz, gałka, adapter, zaślepka, nóżki, haczyk, stojak, podstawka, pokrywka) oraz kreatorów z paska Wstaw (TFT, pokrywa, mocowania, kratka) i skrótem do galerii z wyszukiwaniem.

# FIX07.96

- „Wybierz element”: klik w łukową krawędź pokazuje promień łuku (R i ⌀). „Zapamiętaj promień” + „Zaokrąglij promieniem R…” pozwala dopasować zaokrąglenie innej krawędzi do istniejącego łuku.

# FIX07.95

- „Wybierz element”: menu krawędzi i brzegu otworu ma też „Wyciągnij ścianę przy krawędzi” – uruchamia wyciąganie przylegającej, widocznej ściany płaskiej (np. słupka wokół otworu).

# FIX07.94

- Nowy tryb „◎ Wybierz element” (Modyfikuj): kliknij otwór, krawędź, brzeg otworu lub płaską ścianę, a pojawi się menu z opcjami tylko dla tego elementu (wymiary otworu, gwint, wkładka, zaokrąglenie, faza, wyciągnięcie ściany, szkic na ścianie). Wybrana opcja uruchamia zwykłe narzędzie od razu na klikniętym miejscu. Esc kończy tryb.

# FIX07.93

- Moje kształty: zestaw (i pojedyncza bryła) zrobiony kreatorem, np. skrzynka z zawiasem, pamięta ustawienia kreatora. Po wstawieniu z biblioteki dwuklik otwiera kreator, a nie tylko ogólne „Edytuj bryłę”.

# FIX07.92

- Moje kształty: przy wielu zaznaczonych bryłach panel po prawej ma przycisk „Zapisz zestaw (N) do ‘Moje’…”.
- Zestaw w „Moje” można przemianować: przycisk „Aa” na kafelku zmienia nazwę folderu wszystkich elementów zestawu.

# FIX07.91

Moje kształty – zapis zestawu: kilka zaznaczonych brył trafia do jednego folderu pod wspólną nazwą (z kolorami i wzajemnym położeniem), a przycisk ⧉ na kafelku wstawia cały zestaw naraz.

# FIX07.90

Gwint w otworze – okno mówi, czy otwór ma już gwint („jest już gwint” albo „Brak gwintu”), pamięta to także po zapisie projektu; ostrzeżenie o zwężeniu otworu do rdzenia jest już tylko informacją.

# FIX07.89

Moje kształty – kształt zrobiony kreatorem (np. Organizer) pamięta ustawienia kreatora, więc po wstawieniu z biblioteki dwuklik znów otwiera kreator.

# FIX07.88

Futerał – gdy stół jest zajęty, zestaw zostaje wyśrodkowany na stole zamiast poza nim.

# FIX07.87

Organizer – promienie narożników i wycięcie na wybranej krawędzi własnego konturu.

# FIX07.86

Organizer – własne kontury i edycja punktów. Zawiera poprawki 07.85 HF1.

# FIX07.85 HF1

Organizer – przywrócono odczyt wymiarów w #orInfo. Adapter – komunikat nad formularzem.

# FIX07.85

Organizer – łączenie kieszeni, wspólny ruch i osobne głębokości.

# FIX07.84

Organizer – wycięcia pod palce, wybór strony, średnicy i głębokości.

# FIX07.83

Organizer – szyk kieszeni z podglądem, odstępami X/Y, centrowaniem i cofaniem.

# FIX07.82

Organizer – uchwyty rozmiaru, siatka i wyrównywanie osi oraz krawędzi.

# FIX07.81

Organizer – odstępy według obrysów, bieżący pomiar i obrót kieszeni o 90°.

# FIX07.80

Organizer – swobodne kieszenie i odciski modeli ze sceny.

# FIX07.79

Panel czołowy – wspólne ustawienia czterech otworów, średnice M2–M6, rozstaw osi.

# FIX07.78

Organizer – wymiary komory, osobne dno, przednia komora i podsumowanie.

# FIX07.77

Futerał na figurkę. Kompaktowa wysokość, zagłębienie w mm i podgląd podziału.

# FIX07.76

Skrzynka z zawiasem. Ręczny podział wysokości i niezależne pasowanie zamknięcia.

# FIX07.75

Generator obudów. Przeliczanie obrysu na wnętrze, ustawienia dna, pokrywy, pasowania i schemat w widoku prostym.

# FIX07.74

Wstaw → Kreatory. Katalog, wyszukiwanie ustawień i powiększanie kreatorów.

# FIX07.73

Podział modeli → Cięcie pod kątem. Nachylenie, obrót, przesunięcie i podgląd 3D.

# FIX07.72

Podział modeli → Podziel inną bryłą. Zachowanie fragmentu, zamiana ról i opcjonalne ukrycie narzędzia. Baza FIX07.70.

# FIX07.70

Podział modeli → Krojenie seryjne. Od 2 do 100 plastrów, osie X/Y/Z, liczba lub grubość.

# FIX07.69

Podziel ramką. Początek cięcia i wydzielanie warstwy.

# FIX07.68

Podziel ramką. Opcjonalne ograniczenie głębokości w mm od najbliższego punktu każdej bryły w ramce.

# FIX07.67

Podziel ramką w narzędziu Obetnij ramką. Cięcie na wylot z zachowaniem obu części.

# FIX07.66

Moje kształty. Widok listy, zmiana nazwy, filtr bez folderu, import i eksport.

# FIX07.65

Biblioteka. Duże miniatury, filtr kategorii, licznik i nawigacja po wynikach.

# FIX07.64

Tryby brył, kolory HEX i szacowanie masy.

# FIX07.63

Panel właściwości. Oznaczenia osi, proporcje i obrót o własny kąt.

# FIX07.62

Prawy panel. Przełącznik prowadnic ze stanem, ikony narzędzi, kontrola zaznaczenia i akcje pojedynczych brył w drzewie projektu.

# FIX07.61

Nowe logo amlet3D (nagłówek programu, ikona karty, strona) oraz ikony w menu Projekt i podpowiedzi przycisków Drzewo, Kontrola druku, Historia i CAD w prawym panelu.

# FIX07.60

Przegląd interfejsu: nowe ikony (Dosuń do bryły, Rzutuj na płaszczyznę, Stół 2, Na stół 1/2, Lista skrótów), jednoznaczne nazwy (Lista skrótów / Własne skróty, Zmierz / Pokaż wymiary) i pełna nazwa „Prostopadłościan” w bibliotece.

# FIX07.59

Wyciąganie ściany: wcięcie głębsze niż bryła nie jest już blokowane – bryła zostaje usunięta (Ctrl+Z przywraca).

# FIX07.58

CAD → Parametry projektu → Warianty projektu. Nazwane zestawy zmiennych i przykładowe rozmiary M4, M6, M8 i M10. Zastosuj zapisuje zestawy w projekcie.

# FIX07.57

Przekrój podglądu w osiach XYZ z suwakiem i zmianą strony. Nie zmienia geometrii ani eksportu.

# FIX07.56

Przyciąganie do środków, osi i granic obwiedni sąsiednich części podczas przesuwania. Alt wyłącza przyciąganie.

# FIX07.55

Dodawanie brył biblioteki i wycinaków do grupy aktywnego składnika.

# FIX07.54

Przesuwanie składnika strzałkami XYZ w podglądzie. Wybierz krok od 0,1 do 5 mm.

# FIX07.53

Edycja powiązanych średnic w formularzu składnika. Podświetlenie powiązań, przeliczanie luzu i ścianki, odłączenie zależności oraz walidacja przed zapisem.

# FIX07.52

Edycja wymiarów powiązanych w podglądzie i na scenie. Wpisz wymiar docelowy, aby przeliczyć ściankę lub luz. Zaznacz „Odłącz pasowanie”, by zmienić wymiar niezależnie.

# FIX07.51

Naprawa edycji klikanych wymiarów w oknie Edytuj składniki. Enter lub ✓ zatwierdza, Escape lub × anuluje. Obsługa stałej ścianki.

# FIX07.50

Wymiary na scenie. W panelu zaznaczonego złożenia wybierz składnik, kliknij wartość na modelu i zatwierdź Enterem. Esc anuluje. Wymiary są lokalne, przed skalowaniem złożenia.

# FIX07.49

Kontrola siatki wyniku, rozłącznych powierzchni i cienkich pierścieni. Sprawdzenie kolizji z widocznymi bryłami na żądanie. Przed eksportem użyj też funkcji Kontrola druku.

# FIX07.48

Wzajemne pasowanie średnic i otworów, średnica nominalna śruby, luz na średnicy i stała grubość ścianki.

# FIX07.47

Drzewo operacji, wyłączanie, usuwanie i zmiana kolejności. Tryb sekwencyjny jest opcjonalny dla każdej grupy.

# FIX07.46

Klikane linie wymiarowe w podglądzie składników. Wartości w lokalnych osiach części przed skalowaniem złożenia.

# FIX07.45

Dwuklik złożenia i wybór części w podglądzie, także przez przezroczyste powierzchnie.

# FIX07.44

Stałe powiązania w ramach grupy, centrowanie i styk powierzchni według obwiedni. Wymiary lokalne całego złożenia. Wykrywanie pętli.

# FIX07.43

Edycja parametrów tekstu, nowych kół zębatych i elementów złącznych oraz parametrów wybranych kreatorów jednoczęściowych.

# FIX07.42

Składniki brył i wycinaki. Wspólne wymiary, wyrównanie, średnica góry stożka, promień narożników XY oraz ścianka rury.

# FIX07.41

Podkładka z otworem – niezależna średnica otworu i grubość. Opcjonalne przesuwanie współosiowej rury spoczywającej na podkładce.

# FIX07.40

Edycja części • Zaznacz wynik Grupuj lub Wytnij i wybierz „Edytuj składniki” w prawym panelu. Na liście możesz wybrać także wycinak lub składnik zagnieżdżony. Ustaw wymiary, położenie, obrót i rodzaj operacji. Pozycje są w układzie z chwili łączenia. W polach wymiarów możesz wpisać zmienne projektu. Podgląd nie zmienia sceny. Zastosuj zapisuje jeden krok historii.

# FIX07.39

CAD → Parametry projektu. Definiuj zmienne i wiąż lokalne wymiary X/Y/Z brył. Zmiana liczbowa poza tabelą odłącza zmieniony wymiar. Kreatory specjalne zachowują własne reguły wymiarowania.

# FIX07.38

Historia • Porównuj etapy A i B, nazywaj punkty historii i wracaj do wcześniejszego stanu. Nazwy dotyczą bieżącego stosu Cofnij. Po zmianie wcześniejszego etapu dalsze kroki znikają. Na trwały punkt przywracania pobierz bieżący projekt JSON. Porównanie obejmuje bryły, bez notatek i podkładów.

# FIX07.37

Kontrola druku • Wybierz Kontrola druku. Po analizie możesz podświetlić osobne powłoki siatki i zapisać raport TXT. Osobna powierzchnia może oznaczać również wnętrze pustej bryły. Limit analizy połączeń wynosi 600 tys. trójkątów.

# FIX07.36

Prawy przycisk na scenie otwiera polecenia dla wskazanego obiektu lub zaznaczenia. Przeciąganie nadal przesuwa widok. Shift + prawy przycisk otwiera menu kołowe. Zmień jego zawartość w „Ustaw koło”.

# FIX07.35

Drzewo • Przeciągaj elementy na foldery. Ścieżka np. Robot/Głowa tworzy podfolder. Folder zapisuje się z obiektem w projekcie. Puste foldery pozostają do zamknięcia drzewa. Izolację odwrócisz przez Cofnij lub Pokaż wszystkie.

# FIX07.34

Prowadnice w prawym panelu przyciągają pojedynczą bryłę podczas przesuwania uchwytem XYZ. Ctrl chwilowo uwalnia ruch. Odległość dotyczy obwiedni. Zmienione symbole importu, eksportu, stołów i rzutowania. Anulowanie futerału od razu usuwa przykład i odświeża listę.

# FIX07.33 HF1

Statyczne obrazki mechanizmów zachowują kolejność płócien. W Ctrl+K odróżniono podstawkę pod kubek i podkładkę pod śrubę.

# FIX07.33

Kreatory • Ujednolicony wygląd okien, kontrast, przewijanie, przyciski i obsługa Ctrl+Enter w kreatorach Gridfinity, mechanizmów, elementów złącznych oraz podziału modeli.

# FIX07.32

Profile • Wybierz gotowy tryb pracy lub zapisz własny zestaw opcji. Profil obejmuje ikony, podpisy, poziom pomocy, miniaturę, szerokość i stan paneli.

# FIX07.31

Podpowiedzi • Wybierz poziom pomocy w ☰. Pasek H prowadzi przez etapy narzędzia. Najedź na nieaktywne polecenie, aby sprawdzić wymagania.

# FIX07.30

Panele • Przeciągnij krawędź, aby zmienić szerokość. Strzałka zwija panel. Opcje wysuwania, skupienia i przywracania układu są w ☰.

# FIX07.29

Wstążka • Przycisk ☰ otwiera ustawienia, skróty do grup i opcje zwijania. Przeciągnij ikonę na Mój pasek. Więcej zbiera grupy poza ekranem.

# FIX07.28

Biblioteka • Wpisz nazwę elementu albo kategorii. Gwiazdka zapisuje ulubione, Ostatnie pamięta 16 wyborów. Esc czyści filtr.

# FIX07.27 · Gridfinity

Rozpakuj cały folder i otwórz Modeler3D.html. W lewej bibliotece wybierz kategorię Gridfinity lub wyszukaj ją przez Ctrl+K. Dostępne są podstawa, pojemnik, pojemnik z przegrodami i odcisk modelu. Wynik można dodać do sceny lub pobrać jako STL.

Aby wykonać odcisk, najpierw umieść model na scenie w pozycji do przechowywania. Wybierz Gridfinity → Odcisk modelu, wskaż bryłę, ustaw obrót i luz XY, kliknij Dopasuj do modelu, następnie Oblicz model. Sprawdź podgląd od spodu i z góry.

Siatka ma skok 42 mm, a 1U to 7 mm. Opcjonalny rant dodaje 4,4 mm. Przykładowe pliki STL zawierają podstawę i trzy alternatywne pojemniki 2 × 2. Każda część ma 16 gniazd Ø 6,5 mm o głębokości 2,4 mm na magnesy 6 × 2 mm. Magnesy są opcjonalne. Sprawdź biegunowość przed klejeniem. Przed większym wydrukiem warto wykonać próbę pasowania 1 × 1 na swojej drukarce.

# FIX07.26 · Podział modeli

Wybierz bryłę, a następnie kategorię Podział modeli w lewym panelu. Możesz też wyszukać „podziel” przez Ctrl+K. Sprawdź wymiary stołu, margines XY i typ połączenia. Jeśli model mieści się na stole, wybierz podział ręczny. Kliknij Oblicz podział. Przeciągnij widok, by obracać, i przesuń suwak do zera, by zobaczyć złożenie.

- Podział osiowy na maksymalnie 48 pól według bieżącej orientacji. Puste pola są pomijane. Kilka rozłącznych fragmentów w jednym polu pozostaje w jednym pliku.
- Oddzielne kołki z gniazdami po obu stronach lub klucze motylkowe wsuwane w przelotowe gniazda. Luz dotyczy średnicy lub szerokości. Program szuka do dwóch miejsc na styk i pomija gniazda bez odpowiedniego zapasu materiału. Klucze wymagają pełnego przekroju i zgodnych krawędzi. Sprawdź kolejność wsuwania, szczególnie przy kilku osiach podziału.
- ZIP zawiera numerowane pliki STL i mapę montażu. Numeracja jest w nazwach plików i brył. Zawartość pola jest ustawiona na Z=0. Przed drukiem sprawdź podpory i pasowanie.
- Wstaw kopie na scenę zachowuje oryginalną bryłę. Przy eksporcie całej sceny pamiętaj o oryginale. Najwygodniej pobrać części bezpośrednio z kreatora.

# FIX07.26 · Podział modeli

Wybierz bryłę, a następnie kategorię Podział modeli w lewym panelu. Możesz też wyszukać „podziel” przez Ctrl+K. Sprawdź wymiary stołu, margines XY i typ połączenia. Jeśli model mieści się na stole, wybierz podział ręczny. Kliknij Oblicz podział. Przeciągnij widok, by obracać, i przesuń suwak do zera, by zobaczyć złożenie.

- Podział osiowy na maksymalnie 48 pól według bieżącej orientacji. Puste pola są pomijane. Kilka rozłącznych fragmentów w jednym polu pozostaje w jednym pliku.
- Oddzielne kołki z gniazdami po obu stronach lub klucze motylkowe wsuwane w przelotowe gniazda. Luz dotyczy średnicy lub szerokości. Program szuka do dwóch miejsc na styk i pomija gniazda bez odpowiedniego zapasu materiału. Klucze wymagają pełnego przekroju i zgodnych krawędzi. Sprawdź kolejność wsuwania, szczególnie przy kilku osiach podziału.
- ZIP zawiera numerowane pliki STL i mapę montażu. Numeracja jest w nazwach plików i brył. Zawartość pola jest ustawiona na Z=0. Przed drukiem sprawdź podpory i pasowanie.
- Wstaw kopie na scenę zachowuje oryginalną bryłę. Przy eksporcie całej sceny pamiętaj o oryginale. Najwygodniej pobrać części bezpośrednio z kreatora.

# FIX07.25 · Elementy złączne

- Wybierz kategorię Elementy złączne w lewej bibliotece lub użyj Ctrl+K. Kliknij kafelek, dobierz parametry i przeciągnij podgląd, aby obejrzeć model. Wstaw do druku umieszcza części oddzielnie na scenie.
- Śruba z łbem sześciokątnym lub walcowym z gniazdem sześciokątnym albo rowkiem. Nakrętka, podkładka, pręt i komplet trzech części. Rozmiary M3, M4, M5, M6, M8, M10, M12, M16 i M20. Skok i kierunek gwintu ustawiaj jednakowo dla obu części. Wspólny profil 60° z narzędziem Gwint w otworze. Luz jest dodawany na średnicy otworu, np. 0,35 mm oznacza 0,175 mm promieniowo.
- Połączenie bagnetowe składa się z trzpienia i tulei. Ustaw wypusty w prowadnicach, wsuń do oporu i obróć o 60°. Brak dodatkowego zabezpieczenia przed odkręceniem.
- Elementy są przeznaczone do prototypowania. Geometria nie stanowi gwarancji zgodności z normą wymiarową ani wytrzymałości. Sprawdź podpory i pasowanie na próbnym wydruku.

# FIX07.24 · Mechanizmy

W lewym panelu rozwiń kategorię kształtów i wybierz Mechanizmy. Możesz też wpisać „mechanizmy” po Ctrl+K. Kliknij kafelek, ustaw parametry, uruchom podgląd ruchu, następnie wybierz „Wstaw do druku”. Zaznaczone części można wyeksportować dotychczasowymi narzędziami programu.

- Koło zębate, para kół prostych, para skośna, listwa z kołem oraz słońce, trzy satelity i wieniec. Przekładnia planetarna zakłada nieruchomy wieniec. Jarzmo i osie wykonaj osobno.
- Podgląd 2D przedstawia ruch idealny w przekroju poprzecznym. Nie uwzględnia tarcia, obciążeń, odkształcenia ani dynamiki luzów. Dla pary skośnej stosowany jest moduł poprzeczny, a koła mają przeciwne skręty.
- Kąt przyporu 20°. Boki zębów są przybliżone odcinkami ewolwenty. Poniżej koła zasadniczego zastosowano odcinki promieniowe. Luz obwodowy jest dzielony między obydwa elementy. Przed drukiem zestawu sprawdź pasowanie na próbce i dobierz luz do drukarki.

# FIX07.23

- W kreatorze futerału oblicz odcisk i kliknij „Pobierz 3MF”. Każda część jest osobnym obiektem w jednym pliku w milimetrach. Widok przekroju i kąt otwarcia nie zmieniają układu do druku.
- Przy imporcie wybierz oddzielne obiekty i przypisz filamenty w slicerze. Plik zawiera geometrię bez profilu drukarki. Przy jednej głowicy i różnych materiałach drukuj wkład osobno.

# FIX07.22

Po obliczeniu odcisku kliknij „Pobierz paczkę ZIP”. Każda część trafia do osobnego pliku STL. Klamry mają kolejne numery. Druk.txt zawiera zestawienie materiałów, wymiary, opis montażu i wynik kontroli kolizji. Profil.json możesz wczytać przez „Moje ustawienia”. Modele źródłowe i ich położenia zachowaj osobno w projekcie.

# FIX07.21

- Futerał → Moje ustawienia → Pobierz bieżące ustawienia zapisuje parametry i logo jako JSON. Wczytaj z pliku przywraca ustawienia bez zmiany listy przedmiotów. Cofnij i Ponów działają dla pojedynczego profilu.
- Pobierz wszystkie profile tworzy kopię profili zapisanych w tej przeglądarce. Import kopii dodaje wpisy, a powtarzającym się nazwom nadaje kolejne numery. Import biblioteki nie zmienia ustawień aktualnego futerału.
- Dołączony stackChan_TPU.json wczytaj po wybraniu modelu. Plik nie zawiera siatki STL ani współrzędnych poszczególnych modeli.

# FIX07.18R · zawiera FIX07.17R i wcześniejsze poprawki do FIX07.20

- Pełny ekran w oknie programu. Powrót przez Esc. Cofnij i ponów w kreatorze, również dla ruchów przedmiotów.
- Własne profile w pamięci przeglądarki. Zapisujesz parametry i logo, bez modeli i ich indywidualnych współrzędnych.
- Automatyczny układ rzędów uwzględnia gabaryty, luzy i dostęp na palce. Zachowuje orientację przedmiotów. Powiększ pudełko lub wyczyść wymiary, jeśli wybrany układ nie pasuje.

# FIX07.17R · wydanie rozszerzone na bazie FIX07.20

- Wyjmowany wkład do druku z TPU, PLA lub PETG. Luz montażowy dotyczy każdej strony. Przy różnych materiałach pobierz i wydrukuj osobne pliki z odpowiednimi profilami w slicerze.
- Po obliczeniu odcisku kreator podaje masę i koszt materiałów. Udział materiału uwzględnia też powłokę i dno, więc nie jest procentem wypełnienia z programu do cięcia. Wynik nie obejmuje podpór, strat ani energii.

# FIX07.20

- Po obliczeniu odcisku w kreatorze futerału można pobrać korpus, pokrywę, osobne klamry lub cały komplet jako binarny STL. Każdy plik zachowuje położenie części na stole. Figurka jest pomijana.
- Kąt otwarcia, przekrój i widoczność części dotyczą podglądu. Po zmianie wymiarów lub innych parametrów ponownie oblicz odcisk. Przed drukiem sprawdź komunikaty o kolizjach i rozmiar stołu.

# FIX07.19

- Pod wyborem zawiasu w kreatorze futerału można pobrać próbkę STL. Zawiera obie części jednego zawiasu o długości i liczbie segmentów wynikających z projektu. Przy dwóch zawiasach wystarczy sprawdzić jeden.
- Kreator wyświetla średnice otworów i odstęp między segmentami. Drukuj w zapisanej orientacji z docelowego materiału. Zestaw uszy na wspólnej osi i wsuń prosty odcinek filamentu 1,75 mm. Sprawdź obrót przed wydrukiem futerału.

# FIX07.18

- W kreatorze futerału pasowanie zamknięcia i zawiasów można regulować niezależnie. Starsze projekty przejmują poprzednie ustawienie dla obu pól.
- Wybierz „Języczek wpuszczany z przodu”, ustaw szerokość pudełka i pobierz próbkę STL. Zawiera dwa fragmenty z profilem wybranego zamknięcia. Wydrukuj je w orientacji z pliku i z materiału docelowego. Po obróceniu części z języczkiem o 180° wokół osi X zsuń ją z góry na gniazdo. Próbka pozwala porównać pasowania, ale nie odtwarza ruchu na zawiasach.

# FIX07.17

- W kreatorze futerału wybierz Zamknięcie → Języczek wpuszczany z przodu. Pokrywa ma sprężysty języczek, a korpus gniazdo z rowkiem. Do otwarcia lekko odciągnij końcówkę języczka na zewnątrz.
- Pasowanie zmienia jednocześnie zawias i głębokość zaczepienia. Zacznij od ustawienia Normalnie. Zalecany PETG. Przed drukiem serii sprawdź pasowanie na jednym egzemplarzu.
- Podgląd pokazuje ruch pokrywy bez symulacji sprężystego ugięcia języczka.

# FIX07.16

- Nowe futerały i skrzynki mają domyślnie dwa krótkie zawiasy na wspólnej osi. Wsuń osobny odcinek filamentu 1,75 mm od każdej strony. Długość podaje kreator. Starsze projekty zachowują jeden zawias środkowy.
- W futerale można ustawić promień narożników i fazę 45° na obwodzie dna i wierzchu.
- W sekcji „Napis i logo na pokrywie” można dodać tekst i jednobarwny znak z PNG lub JPG. Wybierz grawer albo wypukłość. Przy wypukłości sprawdź podpory pod pokrywą. Drobne detale sprawdź w podglądzie warstw przed drukiem.

# FIX07.15

- Kreator futerału oferuje dokładność szybką, standardową i wysoką. Gęstsza siatka i większa liczba warstw wydłużają obliczenia. Podgląd podaje przybliżony krok obliczeń, a nie gwarantowaną tolerancję wydruku.
- Luz XY określa poszerzenie wnęki po każdej stronie. Luz Z zwiększa głębokość każdej wycinanej części. Przy 100% zagłębienia figurka spoczywa na dnie i pozostawia luz pod pełną pokrywą. Starsze projekty przejmują poprzedni luz dla obu pól.
- Wysokość pokrywy jest mierzona od styku z korpusem do wierzchu, bez występów zawiasu i zapięcia. Puste pole zachowuje automatyczne proporcje. Jeśli podasz wysokość pokrywy i pozostawisz puste Z, program dopasuje korpus. Jeśli podasz także Z, wysokość korpusu będzie różnicą między Z a wysokością pokrywy.
- Po kliknięciu „Podgląd odcisku” lub „Utwórz” program sprawdza przecięcia powierzchni pokrywy i modeli od 180° do 0° co jeden stopień. Suwak otwarcia pozwala obejrzeć wynik. Czerwona pokrywa oznacza wykryte przecięcie. Ostrzeżenie wstrzymuje tworzenie do ponownego zatwierdzenia. Po zmianie położenia modeli na scenie ponownie przelicz futerał.
- Analiza dotyczy sztywnych siatek w wybranych położeniach. Nie obejmuje sprężystości, luzów zawiasu, kolizji między próbkami, samego styku ani wszystkich możliwych przypadków zawierania brył. Zawsze sprawdź dopasowanie na wydruku.

# FIX07.14

- Wstaw modele na scenę i zaznacz je przed uruchomieniem kreatora albo wybierz „Dodaj ze sceny”. „Usuń z zestawu” zachowuje model na scenie.
- W sekcji „Układ figurek” wybierz element, następnie „Z góry · przesuń”. Przeciągnij myszą albo wpisz współrzędne środka w mm. Pomarańczowy kolor oznacza aktywną figurkę. „Cały zestaw” przesuwa wszystkie elementy razem. „Ułóż w rzędzie” rozstawia środki figur wzdłuż X. Wysokość i orientację części ustaw na scenie przed otwarciem kreatora.
- Opcja „Wycięcia na palce w korpusie” dodaje okrągłe wybrania przy wybranych bokach obrysu każdej figurki. Średnica i głębokość są wspólne. Kreator ogranicza głębokość, aby nie naruszyć dna. Przy nietypowych kształtach lub blisko ustawionych elementach sprawdź położenie i ewentualne łączenie wycięć na podglądzie.
- Kliknij „Podgląd odcisku”, odznacz „Pokrywa”, „Figurka” i „Przezroczysty”, aby obejrzeć wnęki. Przyciemnienie obrazuje głębokość i nie zmienia wydruku.
- Pozycje i parametry wycięć są zapisywane w projekcie. Animacja korzysta z zapisanego układu.

# FIX07.13

- Otwórz Modeler3D.html po rozpakowaniu całego katalogu. Zostaw folder biblioteka obok pliku HTML.
- W kreatorze futerału przeciągnij widok 3D, aby go obrócić. Kółko myszy zmienia powiększenie. Wybierz „Z góry · przesuń”, aby ustawić figurkę, lub wpisz przesunięcia X i Y. Przeciąganie zachowuje bieżącą szerokość i głębokość pudełka.
- Pola X, Y, Z określają wymiary zewnętrzne bez dodatkowych występów. Puste pola oznaczają dobór automatyczny. Przy ręcznym ustawieniu szerokości lub głębokości program pozostawia co najmniej 1,5 mm materiału wokół wnęki wewnątrz ścian. Podział wysokości korpusu i pokrywy wynika z konstrukcji zawiasowej.
- Przy 100% zagłębienia pokrywa jest pełna. Poniżej 100% dostępna jest pokrywa z odciskiem albo wydrążona. W starym projekcie zaktualizuj futerał, żeby przeliczyć pokrywę.
- „Podgląd odcisku” wylicza właściwe bryły korpusu i pokrywy. Suwak przekroju odsłania wnętrze od przodu. Odznacz „Figurka”, żeby obejrzeć samą wnękę. Zmiana parametrów przywraca widok orientacyjny.
- Zmieniono uruchamianie wątku roboczego z dysku. Gdy przeglądarka go blokuje, program oblicza futerał w głównym wątku. W tym czasie interfejs i przerywanie mogą chwilowo nie działać.

# FIX07.12

- Kreator futerału oblicza przekroje, wnęki i bryły w osobnym wątku przeglądarki. Program korzysta z lokalnej biblioteki Manifold.
- Dolny pasek pokazuje postęp etapów i numer warstwy. Procent określa etap pracy, a nie czas pozostały do końca.
- Przycisk „Przerwij” lub Esc zatrzymuje obliczenia bez zamykania kreatora. Ponownie wybierz „Utwórz” albo „Zaktualizuj”, aby spróbować jeszcze raz.
- Kolejne identyczne przekroje nie wymagają ponownego budowania konturu.
- Do pracy zalecana jest aktualna wersja Chrome lub Edge z obsługą modułowych Web Workers.

# FIX07.11

- Animacja futerału korzysta z osobnych kopii. Autozapis zachowuje układ do druku.
- W przeglądarkach z Web Locks aktywne karty otrzymują oddzielne miejsca autozapisu. Kliknij wskaźnik zapisu obok nazwy projektu, aby pobrać ostatnią kopię wybranej karty. Numer może zostać użyty ponownie po zamknięciu karty. Ważne projekty zapisuj też do pliku.
- Nowe futerały zapamiętują wszystkie wskazane części. Wcześniejsze wersje przechowywały tylko jedno powiązanie. Dla dawnego zestawu zaznacz ponownie wszystkie części i utwórz nowy futerał.
- Automatyczny podział korzysta z tych samych przekrojów podczas planowania i tworzenia. Przy równych powierzchniach preferuje niższy wykonalny wariant.
- Podgląd nie rysuje ponownie modelu przy zmianie samej nazwy lub luzu.
- Automatyczne rozmieszczanie uwzględnia wymiary stołu i ostrzega, gdy zestaw wykracza poza jego granice.

# FIX07.10

Po zamknięciu pokrywy w podglądzie futerału klamry nasuwają się na zaczepy. Zakończenie podglądu przywraca układ do druku.

# FIX07.09

Podgląd figurki w kreatorze futerału wyświetla wszystkie trójkąty z buforem głębokości. Zwiększono rozdzielczość podglądu.

# FIX07.08

Futerał domyślnie mieści cały model w korpusie. Wnęka powstaje z dolnego profilu trójkątów, również dla otwartych siatek. Podział pozwala uzyskać drugi odcisk w pokrywie. Luz jest dodawany po bokach oraz w pionie. Dokładność zależy od rozmiaru modelu i podziału na warstwy.

# FIX07.07

Na bazie FIX07.06. Wzór: GridPocket (3D Revolution). Prośba właściciela (20.12): „najpierw zrób odcisk”.

- Kreator „Futerał na figurkę”: gdy silnik nie przyjmuje siatki (dziury, otwarta obudowa), figura powstaje z mapy wysokości (dla każdej komórki z góry najniższy i najwyższy punkt, zamknięte kieszenie w przekroju wypełnione), a gdy i to zawiedzie – z obwiedni wypukłej. Suma Minkowskiego tylko dla brył wypukłych (wklęsłe zawieszały przeglądarkę).

# FIX07.06

Na bazie FIX07.05. Zgłoszenie właściciela (20.12): dwa własne modele dawały błędy „siatka ma dziury” i „Aborted()”.

- Kreator „Futerał na figurkę”: gdy silnik nie przyjmie figurki (dziury, samoprzecięcia, zbyt złożona siatka), kreator sam ją domyka (od FIX07.07 z mapy wysokości), a gdy się nie da, liczy wnękę wg obwiedni wypukłej. O obu przypadkach informuje po utworzeniu. Razem z FIX07.05 (pasek „Pokaż złożone” po utworzeniu, podgląd figurki w oknie).

# FIX07.05

Na bazie FIX07.04. Prośby właściciela (20.12): „Pokaż złożone” ma być od razu dostępne; w wolnym miejscu kreatora pokazać figurkę.

- Futerał na figurkę: pasek „Pokaż złożone” otwiera się sam po utworzeniu/aktualizacji futerału (działa dla każdej figurki, nie tylko dla misia). W oknie kreatora jest podgląd wybranej figurki (z obrotem).

# FIX07.04

Na bazie FIX07.03. Pomysł właściciela (20.12): „pokaż złożone” – animacja na suwaku.

- Futerał na figurkę: podgląd „Pokaż złożone” (Ctrl+K albo przycisk w oknie edycji): suwak i odtwarzanie – pokrywa się otwiera, figurka wchodzi do wnęki, pokrywa zamyka się na zawiasie. Tylko podgląd; „Zakończ podgląd” przywraca dawne położenie. Futerały z FIX07.03 wymagają jednorazowego „Zaktualizuj”.

# FIX07.03

Na bazie FIX07.02. Zgłoszenie właściciela (20.12): górne warstwy wnęki przeszkadzają we włożeniu figurki; brak podglądu i powrotu do edycji.

- Kreator „Futerał na figurkę”: dla każdego przekroju figurki wnęka biegnie pionowo ku brzegowi (korpusu, a w pokrywie ku jej brzegowi), więc nic nie zahacza przy wkładaniu. Powrót do edycji: dwuklik na futerale albo figurce, „Zaktualizuj” podmienia części (te same pola i miejsce); ustawienia są w projekcie (wz.kind snug / snugfig).

# FIX07.02

Na bazie FIX07.01. Prośba właściciela (20.12): przesuwanie odcisku w dół i w górę, pokrywa z wycięciem lub bez.

- Kreator „Futerał na figurkę”: suwak i pole „Zagłębienie figurki w korpusie [% wysokości]” (10–100, przełącza podział na „własne zagłębienie”); lista „Pokrywa”: z odciskiem górnej części albo pusta, bez wycięcia (wtedy pokrywa jest wyższa tak, by przykryć wystającą górę).

# FIX07.01

Na bazie FIX07.00. Zgłoszenie właściciela (zrzut ekranu: wnęka niemal zamknięta od góry).

- Kreator „Futerał na figurkę”: figurka dzielona poziomo w swoim najszerszym miejscu; dolna część ma odcisk w korpusie, górna w pokrywie (dotąd cała siedziała w korpusie i zaokrąglony czubek zamykał wnękę). Nowa lista „Podział figurki”: w najszerszym miejscu (domyślnie) / w połowie wysokości / cała w korpusie (płaska figurka). Skrzynka z zawiasem: pokrywa może dostać wnękę (bez zmian dla zwykłych skrzynek).

# FIX07.00

Na bazie FIX06.99. Za zgodą właściciela (prośba z 20.12).

- Kreator „Futerał na figurkę”: przy pustej scenie sam wstawia przykładową figurkę (miś leżący na plecach); „Anuluj” ją usuwa. Przyciski w oknie: „Wstaw przykładową figurkę” i „Wczytaj swój model (STL/OBJ)…” (okno kreatora zamyka się na czas wyboru jednostek i otwiera ponownie z wczytanym modelem).

# FIX06.99

Na bazie FIX06.98. Za zgodą właściciela (wybór „Lista w oknie + auto”, 20.12).

- Kreator „Futerał na figurkę”: lista brył ze sceny w oknie (bez zamykania okna); jedna bryła na scenie jest wybierana sama; zaznaczone przed otwarciem są ustawione na liście.
- Poprawiony kolor czcionki w polu z nazwą figurki (jasny napis na jasnym tle był niewidoczny).

# FIX06.98

Na bazie FIX06.97. Za zgodą właściciela („tak”, 20.12; pomysł: pudełko dopasowane do figurki, wzór: 3D Snug Fit).

- Kreator „Futerał na figurkę”: kafelek w „Gotowe modele 3D”, hasła w wyszukiwarce (futerał, etui, figurka, wnęka…). Zaznaczasz figurkę 3D (jedną lub kilka brył), a program buduje skrzynkę z zawiasem (korpus, pokrywa, klamry albo zatrzask) z wnęką o kształcie figurki powiększonej o luz (0,1–2 mm, domyślnie 0,5). Do ustawienia: ścianka wokół wnęki, dno pod figurką, obrót figurki w pudełku (0/90/180/270°), zamknięcie i pasowanie zawiasu. Figurka leży w korpusie, wnęka jest otwarta od góry; pokrywa tylko ją przykrywa. Figurka powinna być zamkniętą bryłą (do ok. 150 tys. trójkątów); wnętrze do 250 × 200 × 150 mm.
- Zmiana w kreatorze „Skrzynka z zawiasem” (bez zmiany wyglądu i działania): wewnętrzny haczyk pozwalający wypełnić korpus i wyciąć wnękę.

# FIX06.97

Na bazie FIX06.95; łączy nocne wydania FIX06.96 i FIX06.97 (nie publikowano ich osobno). Za zgodą właściciela (stała zgoda na publikację po zielonych testach).

- Kreator „Nóżki do mebli” (FIX06.96): kafelek w „Gotowe modele 3D” i hasła w wyszukiwarce (nóżki, stopki, krzesło, regał…). Mocowanie „Na wkręt” (otwór przelotowy + schowany łebek, od spodu) albo „Do przyklejenia”. Gotowe ustawienia: Pod krzesło 30 mm, Pod regał 40 mm, Klejone 20 mm; średnice 8–80 mm, wysokość 3–60 mm, 1–8 sztuk w rzędzie. Nóżka zwęża się ku górze (druk bez podpór, dołem na stole). Podgląd z boku, edycja dwuklikiem, wpisy w Bibliotece.
- Prosta obudowa, „Dwa otwory w spodzie (na ścianę)” (poprawka błędu): w bardzo małych pudełkach (ok. 41×41 mm) otwory wchodziły na zagłębienia pod gumowe nóżki. Teraz program szuka wolnego miejsca (także gdy jest włączony akumulator), a przy zmianie nóżek lub grubości ścianki przelicza otwory.

# FIX06.95

Na bazie FIX06.94. Za zgodą właściciela („zaślepka”, 19.12) – kolejny kreator w kategorii „Gotowe modele 3D”.

- Kreator „Zaślepka”: kafelek w „Gotowe modele 3D” i hasła w wyszukiwarce (zaślepka, zatyczka, kapturek, nasadka…). Dwa rodzaje: „Do otworu (wtyczka)” z kołnierzem i „Na rurkę lub nóżkę (nasadka)”. Gotowe ustawienia: Otwór 6 mm, Otwór 20 mm, Rurka 25 mm; średnica 3–100 mm, luz 0–1 mm, długość 3–40 mm. Podgląd z boku, edycja dwuklikiem, druk bez podpór.

# FIX06.94

Na bazie FIX06.93. Za zgodą właściciela („następny kreator”, 19.12) – kolejny kreator w kategorii „Gotowe modele 3D”.

- Kreator „Pokrywka na słoik”: kafelek w „Gotowe modele 3D” i hasła w wyszukiwarce (pokrywka, przykrywka, zakrętka, słoik…). Gotowe ustawienia: Mały słoik (43 mm), Słoik 66 mm, Duży słoik (82 mm); średnica słoika 30–150 mm, luz 0–1 mm, wysokość osłony 5–40 mm, grubość wieczka i ścianki. Podgląd przekroju z boku, edycja dwuklikiem, druk płaską górą na stole bez podpór.

# FIX06.93

Na bazie FIX06.92. Za zgodą właściciela (propozycja z 19.12: „za dużo tych gadżetów w głównym oknie”).

- Ekran startowy: kafelki Nowy, Obudowa, Panel czołowy oraz nowy „Gotowe modele 3D”. Po jego kliknięciu: Adapter, Skrzynka z zawiasem, Gałka, Organizer, Haczyk, Stojak na telefon, Podstawka pod kubek; „Wróć do wyboru” wraca. Kreatory działają jak dotąd.

# FIX06.92

Na bazie FIX06.91. Za zgodą właściciela („następne !”, 19.12) – kolejny kreator.

- Kreator „Podstawka pod kubek”: kafelek na ekranie startowym i hasła w wyszukiwarce (podstawka, podkładka, szklanka, garnek…). Gotowe ustawienia: Kubek, Szklanka, Gorący garnek; kształt okrągły/kwadratowy, grubość 3–20 mm, brzeg wokół 0–10 mm. Podgląd z boku, edycja dwuklikiem.

# FIX06.91

Na bazie FIX06.90. Za zgodą właściciela („Pole Pochyl o … stopni”, 19.12).

- Panel bryły: grupa „Pochylenie” z polem kąta (1–90°, domyślnie 15°, wartość jest pamiętana) i przyciskami „do przodu” / „do tyłu”. Pola obrotu X/Y/Z działają jak dotąd.

# FIX06.90

Na bazie FIX06.89. Za zgodą właściciela („tak zgoda” 19.12) – nowy kreator z testu UX („stojak na telefon”).

- Kreator „Stojak na telefon”: kafelek na ekranie startowym i hasła w wyszukiwarce (stojak, podstawka pod telefon, tablet…). Gotowe ustawienia: Telefon, Telefon w grubym etui, Tablet; pochylenie oparcia 55°/65°/75°; opcjonalne wycięcie na kabel ładowarki. Podgląd z boku z telefonem, edycja dwuklikiem, drukuje się na boku bez podpór.

# FIX06.89

Na bazie FIX06.88. Poprawka błędu z testu UX („stojak na telefon”), bez zmian wyglądu.

- Kształt z biblioteki wstawiany w widoku z boku (Przód/Bok/Tył/Lewy): promień myszy prawie równoległy do stołu dawał pozycję rzędu tysięcy milimetrów od stołu. Pozycja jest teraz ograniczona do ±600 mm.

# FIX06.88

Na bazie FIX06.87. Za zgodą właściciela („pierwszy” 19.12) – zmiana prostego okna zapisu do druku (propozycja z testu UX).

- Okno „Zapisz do druku” (STL/3MF): pod zdaniem opisu widoczny przełącznik „Zapisz też projekt (.json), żeby móc go potem edytować”. Domyślnie wyłączony; wybór jest pamiętany. Po zapisaniu pliku do druku program zapisuje projekt tak, jak „Zapisz” (Ctrl+S).

# FIX06.87

Na bazie FIX06.86. Za zgodą właściciela („Utwórz i publikuj”), propozycja z nocnego testu UX.

- Kreatory z podglądem 3D na żywo: przy błędnych wartościach stary podgląd jest wyszarzony (do tej pory wyglądał jak aktualny). Po poprawce wraca do normy.

# FIX06.86

Na bazie FIX06.85. Za zgodą właściciela („tak rób”), propozycja z nocnego testu UX.

- Kreator „Gałka na oś”: do listy gotowych ustawień osi dopisane: oś ząbkowana 6 mm (mierzona po czubkach ząbków) oraz małe osie okrągłe 4 mm i 3 mm.

# FIX06.85

Na bazie FIX06.84. Drobne rozszerzenie słów wyszukiwarki, bez zmiany wyglądu.

- Wyszukiwarka (Ctrl+K): „brelok”, „breloczek” i „zawiesić” prowadzą do kreatora haczyka / wieszaka.

# FIX06.84

Na bazie FIX06.83. Drobna poprawka kreatora gałki z nocnego testu UX, bez zmiany układu.

- Kreator „Gałka na oś”: gdy wpisałeś błędną średnicę lub wysokość gałki, rysunek „Oś – tak ją zmierz” znikał – dokładnie wtedy, gdy początkujący potrzebuje podpowiedzi. Rysunek zostaje, dopóki sama oś jest wpisana poprawnie.

# FIX06.83

Na bazie FIX06.82. Zmiana kreatora haczyka za zgodą właściciela (propozycja z testu UX).

- Kreator haczyka: „Co wieszasz” jako trzy kafelki na początku zamiast listy rozwijanej; kliknięcie ustawia wymiary.

# FIX06.82

Na bazie FIX06.81. Dwie drobne poprawki kreatora haczyka z testu UX (początkujący), bez zmiany układu.

- Esc lub „Anuluj” w kreatorze haczyka nie kasuje wpisanych wartości; po „Utwórz” kreator zaczyna od nowa.
- Mocowanie pod blatem: podpowiedź, że wkręty mają być krótsze od grubości blatu o co najmniej 5 mm.

# FIX06.81

Na bazie FIX06.80. Poprawka wydajności, bez zmian wyglądu.

- Wydrąż: bryła z dużą liczbą trójkątów (np. z gładkim wgłębieniem) nie jest przeliczana przy każdej zmianie grubości i kliknięciu ściany (zawieszało program na kilka sekund). Liczenie odbywa się raz, po przycisku „Wydrąż”; panel mówi o tym wprost.

# FIX06.80

Na bazie FIX06.79. Zmiana tekstów (za zgodą właściciela), bez zmiany układu.

- Obudowa: ujednolicone słownictwo – „gumowe nóżki” zamiast „stopki” w nagłówku ustawień, etykietach, komunikatach o błędach i podpowiedzi przy kliknięciu w model.

# FIX06.79

Na bazie FIX06.78. Tylko poprawka błędu, bez zmian wyglądu.

- Obudowa dobrana do płytki: słupek pod śrubę wchodził w skraj otworu na Ethernet/USB (Raspberry Pi 3/4/5) i na gniazdo DC (Uno). Ścianka z takim portem jest teraz dłuższa o tyle, by słupek mieścił się obok otworu.

# FIX06.78

Na bazie FIX06.77. Tylko poprawka błędu, bez zmian wyglądu.

- Przycisk „Nowy” (menu Plik) znów pokazuje ekran startowy z kreatorami: wcześniej, po wybraniu „Nowy” albo po zamknięciu kreatora na pustym stole, ekran nie wracał i nie dało się otworzyć kolejnego kreatora z menu początkowego. Otwarty panel obudowy jest przy tym zamykany.

# FIX06.77

Na bazie FIX06.76. Tylko poprawka błędu, bez zmian wyglądu.

- Prosta obudowa: przy małym pudełku (zewnętrznie poniżej 45 mm, np. głębokość wnętrza 40 mm) „Gotowe” nie jest już zablokowane komunikatem o „stopkach w narożnikach”. Domyślne gumowe nóżki wyłączają się same (z krótką informacją) i wracają, gdy pudełko urośnie. Ręcznie włączone nóżki w małym pudełku nadal ostrzegają.

# FIX06.76

Na bazie FIX06.75. Tylko poprawka błędu, bez zmian wyglądu.

- Organizer: zmiana wymiaru (panel Wymiary, pola na scenie, uchwyt w rogu, narzędzie „Skaluj”, także przy kilku zaznaczonych bryłach) buduje organizer od nowa – ścianki i przegródki zachowują wpisane wymiary zamiast się rozciągać.

# FIX06.75

Na bazie FIX06.74. Zmiana wyglądu ekranu startowego (za zgodą właściciela).

- Ekran startowy: zamiast długich kart – małe kafelki z ikoną i podpisem (opis po najechaniu myszą), mieści się też na telefonie. Dodany kafelek „Haczyk / wieszak” otwierający kreator haczyka. Kolejność i działanie pozostałych kafelków bez zmian.

# FIX06.74

Na bazie FIX06.73. Tylko poprawka błędu, bez zmian wyglądu.

- Skalowanie kilku zaznaczonych brył naraz (narzędzie „Skaluj”) nie rozciąga już gałki i haczyka: każda jest budowana od nowa w nowym rozmiarze (otwory i szczeliny zachowują wymiary), a skala wraca do 1.

# FIX06.73

Na bazie FIX06.72.

- Kliknięcie w logo „Modeler 3D” otwiera stronę programu (https://pigulka.github.io/modeler3d/) w nowej karcie. Wygląd bez zmian, kursor zmienia się na rękę.

# FIX06.72

Na bazie FIX06.71 (beta). Tylko poprawka błędu, bez zmian wyglądu.

- Haczyk: zmiana rozmiaru (panel Wymiary, pola na scenie, uchwyt w rogu, narzędzie „Skaluj”) nie rozciąga już szczeliny na blat ani otworów na wkręty – haczyk jest budowany od nowa (szerokość Szer = miejsce na pałąk, Głęb = miejsce nad hakiem, przy haku na ścianie zagięcie; Wys = szerokość haka). Wcześniej np. po zmianie wymiaru haczyk nie pasował na blat. Zbyt mały lub duży wymiar daje komunikat i nic się nie zmienia.
- Gałka i haczyk: gdy przeciągnięcie uchwytu w rogu daje rozmiar poza zakresem, bryła wraca też na swoje miejsce (wcześniej potrafiła zostać nad stołem albo pod nim).

# FIX06.71

Na bazie FIX06.70.

- Nowy „Kreator haczyka / wieszaka” (słuchawki, klucze, torba): nasuwany na blat bez wiercenia, przykręcany pod blatem albo na ścianie. Widok z boku z blatem lub ścianą, podgląd 3D, druk na boku bez podpór, dwuklik otwiera edycję.
- Wyszukiwarka (Ctrl+K): „haczyk”, „wieszak”, „uchwyt na słuchawki” otwierają kreator (wcześniej „haczyk” nie znajdował nic, a „wieszak” prowadził do ucha na śrubę).

# FIX06.70

Na bazie FIX06.69.

- Karta „Organizer z przegródkami” na ekranie startowym (odtworzona z opisu z przekazu 2026-12-16-c).

# FIX06.69

Na bazie FIX06.68 (beta). Tylko poprawki błędów, bez zmian wyglądu.

- Klawisz Esc zamyka okno zapisu do druku otwarte przyciskiem „Eksport STL” (i inne okna programu z przyciskiem „Anuluj”).
- Wyszukiwarka: „drukuj”, „wydrukuj” i „chcę to wydrukować” prowadzą do zapisu pliku do druku (wcześniej pierwsze były narzędzia drugiego stołu albo nie ten wynik).
- Wyszukiwarka: „wkład do szuflady” pokazuje najpierw kreator organizera, nie wkładki gwintowane.

# FIX06.68

Na bazie FIX06.67 (main cc52ab3).

- Nowy „Kreator organizera z przegródkami” (tacka na biurko albo do szuflady): podajesz szerokość, głębokość, wysokość i liczbę przegródek; opcjonalnie długa przegródka z przodu na długopisy. Są trzy gotowe zestawy, widok z góry z rozmiarem każdej przegródki i podgląd 3D. Drukuje się dnem na stole, bez podpór; dwuklik otwiera edycję.
- Kreator otwiera się z wyszukiwarki (Ctrl+K): „organizer”, „przegródki”, „przybornik”, „długopisy”. Wcześniej wyszukiwarka nic na te słowa nie znajdowała. Ekran startowy i pasek bez zmian.
- Rozciągnięty organizer przy edycji jest przeliczany na rzeczywiste wymiary, więc ścianki wracają do wpisanej grubości.

# FIX06.67

Na bazie FIX06.66.

- Kreator gałki: lista „Gotowe ustawienia osi” (potencjometr 6 mm ze ścięciem, potencjometr lub enkoder 6 mm okrągła, 6,35 mm okrągła). Wybór wypełnia wymiary osi, więc nie trzeba mierzyć; resztę można nadal zmienić.
- Gałka przeskalowana w starszej wersji (otwór rósł razem z gałką): przy otwarciu w kreatorze program sam przelicza ją na rzeczywiste wymiary zewnętrzne, a otwór zostaje jak wpisany. Po „Zaktualizuj” skala wraca do 1 – nie trzeba robić gałki od nowa.

# FIX06.66

Na bazie FIX06.64 (opublikowanej); zawiera też zmianę z FIX06.65, która nie została opublikowana.

- Gałka: każdy sposób zmiany rozmiaru – panel Wymiary, pola na scenie, czerwony uchwyt w rogu i uchwyty narzędzia „Skaluj” – zmienia tylko część zewnętrzną (średnicę i wysokość). Otwór na oś i ścięcie zostają takie, jak wpisano w kreatorze. Po puszczeniu myszy gałka jest budowana od nowa, więc skala wraca do 1. Zbyt mała średnica daje komunikat zamiast zepsutej bryły.

# FIX06.65 (nieopublikowana, jej zmiana jest w FIX06.66)

Na bazie FIX06.64 (opublikowanej).

- Gałka: zmiana wymiarów (panel Wymiary albo pola na scenie, także z „Proporcjami”) zmienia już tylko część zewnętrzną – średnicę i wysokość gałki. Otwór na oś i ścięcie zostają takie, jak wpisano w kreatorze (wcześniej rosły razem z gałką, więc nie pasowały do osi). Zbyt mała średnica daje komunikat zamiast zepsutej bryły. Cofnij przywraca poprzedni rozmiar.

# FIX06.64

Na bazie FIX06.63 (beta). Zawiera też nieopublikowane FIX06.61, 06.62 i 06.63.

- Usunięcie bryły usuwa teraz także obraz podkładu przypięty do niej. Program mówi o tym w komunikacie. „Cofnij” (Ctrl+Z) przywraca bryłę razem z obrazem, „Ponów” usuwa oba. Obraz, który nie jest przypięty do bryły, zostaje jak dawniej.
- Ekran startowy ma nową kartę „Gałka na oś”, która otwiera kreator gałki. Ekran startowy ma teraz sześć kart (zmiana wyglądu za zgodą właściciela). Na niskich i wąskich ekranach (np. telefon) karty są nieco ciaśniejsze, żeby wszystkie mieściły się bez przewijania.

# FIX06.63

Na bazie FIX06.62 (beta). Tylko poprawka błędu, bez zmian wyglądu.

- Zmiana wymiaru nie odrywa już bryły od stołu. Dotyczy pola „Wys” w prawym panelu oraz pól Szer./Głęb. na scenie przy włączonych „Proporcjach” – wcześniej po zmniejszeniu bryła wisiała nad stołem i wydruk by się nie udał. Teraz spód zostaje tam, gdzie był.

# FIX06.62

Na bazie FIX06.61 (beta).

- Nowy „Kreator gałki na oś” (pokrętło do potencjometru, enkodera, regulatora): podajesz oś (okrągła ze ścięciem, okrągła, kwadratowa), jej wymiary i wielkość gałki, a program robi otwór z luzem. Opcje: rowki pod palce i kreska wskaźnika. Gałka leży gotowa do druku, bez podpór; dwuklik otwiera edycję.
- Kreator otwiera się z wyszukiwarki (Ctrl+K): „gałka”, „pokrętło”, „potencjometr”. Wcześniej na „gałka” wyszukiwarka nic nie znajdowała.
- Ważne: kreator nie był sprawdzany na prawdziwej drukarce – jeśli gałka wchodzi za ciasno lub za luźno, zmień pasowanie.

# FIX06.61

Na bazie FIX06.60.

- „Ułóż obudowę wg płytki” z ekranem w pokrywie: wycięcie „Dostęp do GPIO”, które zachodziłoby na okno ekranu (dawało jedno okno w kształcie litery L), jest pomijane, a w notatce kreatora jest o tym informacja.

# FIX06.60

Na bazie FIX06.59.

- „Wyciągnij ścianę”: wcięcie (wartość ujemna) górnej ścianki po „Wydrąż” zostawiało cienką warstwę na wnęce, wystającą nad obniżoną ścianką. Teraz ścianka jest usuwana w całości.
- „Pokrywa do zaznaczonej obudowy”: gdy obudowa ma otwór w ścianie (np. na USB), pokrywa wychodziła jako sam cienki pierścień, bez płyty. Obrys jest teraz liczony z kilku wysokości, więc płyta pokrywy jest pełna.
- „Pokrywa do zaznaczonej obudowy”: wpust pokrywy omija słupki w narożnikach obudowy (wycięcia z luzem), żeby pokrywa dała się założyć.
- „Pokrywa do zaznaczonej obudowy”: nowa opcja „Otwory na śruby w pokrywie” – otwory nad słupkami z otworami w obudowie, ze średnicą do wyboru (domyślnie 3,4 mm). Domyślnie wyłączona.
- „Pokrywa do zaznaczonej obudowy”: wpust jest liczony od najwęższego otworu obudowy na swojej głębokości, więc zaokrąglona lub ścięta górna krawędź nie rozsuwa go ani nie wycina. Wcześniej: liczony od rzeczywistego otworu obudowy tuż pod górną krawędzią (nie od grubości ścianki z okna), co pasuje do obudów z uskokiem na pokrywę.
- Pasek narzędzi: przyciski Cofnij i Ponów są zawsze na samym początku paska i przypięte – nie znikają przy przewijaniu ani gdy nie ma jeszcze historii (wtedy są wyszarzone).

# FIX06.59

Na bazie FIX06.58.

- Skrzynka z zawiasem: po próbnym wydruku otwór w pokrywie był za luźny (kołek latał). Zmniejszony: ciasno 2,1 mm, normalnie 2,25 mm, luźno 2,45 mm (było 2,2 / 2,4 / 2,6). Otwór w korpusie bez zmian. Pasowanie nadal zależy od drukarki – drukuj najpierw próbkę.

# FIX06.58

Na bazie FIX06.57.

- Skrzynka z zawiasem: „Tylko próbny kawałek zawiasu” – próbka pokrywy miała ucho przecięte w połowie (otwór na kołek był otwartym rowkiem), więc nie dało się sprawdzić pasowania. Teraz ucho jest pełne, tak jak w całej skrzynce.

# FIX06.57

Na bazie FIX06.54. Zbiera zmiany z FIX06.55 i FIX06.56 (nie były publikowane osobno).

- Nowy kreator „Skrzynka z zawiasem” (karta na ekranie startowym i wyszukiwarka Ctrl+K): podajesz wymiary wnętrza, program robi korpus, pokrywę i zawias z tyłu. Kołkiem jest kawałek filamentu 1,75 mm (kreator podaje długość).
- Zamknięcie: osobne klamry (domyślnie) albo zatrzask w pokrywie; pasowanie ciasno / normalnie / luźno. Opcje: przejście na kable z tyłu i próbny kawałek zawiasu.
- Części leżą gotowe do druku, bez podpór; układ uwzględnia pole druku, a gdy wszystko naraz się nie mieści, program o tym mówi. Dwuklik na części otwiera edycję.
- Ważne: pasowanie zawiasu zależy od tolerancji Twojej drukarki. Zanim wydrukujesz całą skrzynkę, wydrukuj próbkę zawiasu („Tylko próbny kawałek zawiasu”) i w razie potrzeby zmień pasowanie. Kreator nie był sprawdzany na prawdziwej drukarce (pasowanie zawiasu, siła klamer).
- Przy liczbach wymiarów bryły są podpisy: Szer. (X), Głęb. (Y), Wys. (Z).
- Obudowa: otwory „na ścianę” nie wypadają już na ramce „Miejsce na akumulator” – przesuwają się na wolne miejsce; gdy go brak, program o tym mówi.
- Obudowa: gdy słupki pod śruby w rogach wchodziłyby na akumulator (mała obudowa), program ostrzega i podaje, o ile powiększyć szerokość lub głębokość.
- Edycja kreatorem panelu, adaptera lub wyświetlacza nie kasuje już kopii tego elementu.

# FIX06.54

Na bazie FIX06.53.

- Uchwyt w rogu zaznaczonej bryły (czerwony kwadrat) skaluje ją proporcjonalnie we wszystkich wymiarach (długość, szerokość i wysokość tym samym współczynnikiem); przeciwny róg i podstawa na stole stoją w miejscu. Wcześniej rozciągał tylko X i Y niezależnie.

# FIX06.53

Na bazie FIX06.52. Dalsze ujednolicenie kolorów i podpowiedź przy wymiarach:

- Pozostałe niebieskie akcenty i napisy (tytuł karty narzędzia, ramki, plakietki, tryb ciemny) zmienione na ten sam zielony.
- Suwaki, pola wyboru (ptaszki) i przełączniki mają zielony akcent; przekrój tnie bryłę na zielono zamiast pomarańczowego.
- Zaznaczony tekst w polach (np. liczba wymiaru po kliknięciu na scenie) jest zielony zamiast niebieskiego.
- Klik w liczbę wymiaru na scenie podświetla ten sam parametr (Szer / Głęb / Wys) w prawym panelu; po wyjściu z pola podświetlenie znika.

# FIX06.52

Na bazie FIX06.51. Jednolity, zielony kolor zaznaczeń i podkreśleń (#258f55, jak krawędzie w bibliotece):

- Zaznaczona bryła na scenie: zielone krawędzie i zielona poświata; podgląd wstawianej bryły też zielony.
- Aktywne przyciski, zaznaczone wiersze listy Elementy, zakładki, pola w ramce i przyciski „OK” w oknach – zielone zamiast niebieskich.
- Bez zmian: kolory brył, rysunki techniczne (okna, wnęki), logo.

# FIX06.51

Na bazie FIX06.50.

- Biblioteka kształtów (lewy panel): miniatury w jasnym stylu szkicowym – pastelowe wypełnienie w kolorze bryły i zielone krawędzie, zamiast ciemnych, nasyconych brył. Tylko wygląd miniatur: scena 3D, kolory brył i eksporty bez zmian.
- Zakładka „Moje kształty” ma ten sam jasny styl miniatur, żeby cała biblioteka wyglądała jednakowo.
- Nowe bryły w bibliotece: Zaokrąglony prostokąt (40×30×10), Deska (100×50×18), Listwa (100×20×8) i Podkładka z otworem (Ø20, otwór Ø10, grubość 2). Rozmiar zmieniasz w panelu Właściwości.

# FIX06.50

Na bazie FIX06.49. Podkład (obraz do przerysowania na ściance):

- Obraz ma własny wiersz na liście „Elementy”: klik zaznacza, oko ukrywa (zapisuje się w projekcie).
- Delete usuwa zaznaczony obraz, a nie płytkę pod nim; Ctrl+Z / Cofnij przywraca (także po „Usuń” w panelu).
- Po wycięciu („Szkic na ścianie”, „Przetnij”) obraz nie zapada się w bryłę i dalej jest do niej przypięty.
- Panel „Podkład” otwiera się pod listą „Elementy” i już jej nie zasłania.
- Nowy obraz mieści się w klikniętej ściance.
- „Szkic na ścianie” z panelu od razu bierze ściankę z obrazem.
- Wyszukiwarka Ctrl+K znajduje Podkład po „zdjęcie”, „rysunek”, „szablon”, „przerysuj”.

# FIX06.49

Na bazie FIX06.48 beta.

- Wyszukiwarka Ctrl+K rozumie opis zadania, nie tylko nazwę narzędzia: „chcę zrobić pudełko na płytkę”, „otwór na przycisk”, „rząd potencjometrów”, „chcę połączyć dwie rury”, „zrobić napis na pokrywie”. Słowa łączące są pomijane, końcówki odmiany ignorowane; więcej słów-kluczy w kreatorach panelu i adaptera. Wygląd bez zmian.

# FIX06.48 (nieopublikowana osobno – w wydaniu FIX06.49)

Na bazie FIX06.47.

- Kreator obudowy: nowa płytka „Seeed XIAO ESP32 (C3, C6, S3)” – 21×17,8 mm, wycięcie na USB-C na środku krótszego boku. Obrys z danych producenta; pozycja USB-C wg zdjęcia płytki (dokładny rysunek DXF do weryfikacji).

# FIX06.47

Na bazie FIX06.46.

- Kreator obudowy: nowa płytka „Raspberry Pi 3B+ / 3B” (85×56 mm, otwory 58×49). Pozycje wycięć (zasilanie micro-USB, HDMI, audio, Ethernet, 2×2 USB, karta microSD) i otworów wzięte z oficjalnych rysunków mechanicznych Raspberry Pi.

# FIX06.46

Na bazie FIX06.45.

- Porządek we wstążce: nieaktywne narzędzia (wyszarzone) nie są już pokazywane – widzisz tylko to, co w tej chwili działa. Grupa bez żadnego aktywnego narzędzia znika razem z podpisem. Pasek nie wychodzi poza ekran. Dotyczy też „★ Mój pasek” (także odpiętego). Po zaznaczeniu bryły odpowiednie narzędzia pojawiają się same; wszystkie funkcje i wyszukiwarka Ctrl+K działają jak dotąd.

# FIX06.45

Na bazie FIX06.44.

- Nowe: „Kreator adaptera / redukcji” (wyszukiwarka Ctrl+K: „adapter”, „redukcja”, „przejściówka”, „wąż odkurzacza”). Dla każdego końca wybierasz, czy wchodzi do środka, czy nakłada się na zewnątrz, i podajesz zmierzoną średnicę oraz długość; pasowanie ciasno / normalnie / luźno i grubość ścianki mają wartości domyślne.
- Ekran startowy: nowa karta „Adapter / Redukcja” otwiera kreator.
- Edycja adaptera zachowuje kolor, blokadę i wysokość nad stołem i ostrzega, gdy był przeskalowany; adapter można zapisać w bibliotece jako wpis parametryczny.
- Wynik to jedna szczelna bryła ze stożkowym przejściem 40°, drukowalna bez podpór, postawiona na stole szerszym końcem. Dwuklik otwiera edycję. „Prosta rura” i starsze projekty bez zmian.

# FIX06.44

Na bazie FIX06.43.

- Wyszukiwarka narzędzi (Ctrl+K) zna „Kreator panelu czołowego”: wpisz „panel”, „front”, „emblemat”, „korektor” – Enter otwiera kreator.
- Panel czołowy: przycisk „Szyk…” powiela zaznaczony element w rzędzie (poziomo lub pionowo): ile sztuk, stały odstęp albo „równo na całej szerokości” z marginesem (np. 10 potencjometrów korektora). Rząd „równo” sam się przelicza po zmianie wymiarów panelu. „Rozbij szyk” zwraca zwykłe elementy.
- Panel czołowy: element może trzymać odstęp od lewej/prawej oraz górnej/dolnej krawędzi po zmianie wymiarów panelu (domyślnie zostaje względem środka, jak dotąd; otwory mocujące nadal idą za rogami). Przy wyjściu poza panel ostrzeżenie podpowiada poprawkę.
- Panel czołowy: cały szyk przesuwa się razem (przeciąganie myszą albo pola X/Y zaznaczonego elementu); okno kreatora można przesuwać za nagłówek i przewijać.
- Podgląd 3D na żywo w kreatorach odświeża się po każdej zmianie parametrów (także po dodaniu otworu i przeciągnięciu), bez klikania w inny obiekt.

# FIX06.43

Na bazie FIX06.42.

- Ekran startowy: „Własny model” zmienił nazwę na „Nowy” i stoi na górze. Karta „Panel” nazywa się „Panel czołowy” i otwiera kreator płaskiego panelu (prostokąt z otworami, napisami, ramką), czyli ozdobny element albo front obudowy. Skrzynka z panelem czołowym jest nadal dostępna: Obudowa → Wszystkie ustawienia → Zamknięcie.

# FIX06.42 – wydanie stabilne

Na bazie FIX06.41.

- Rura z biblioteki ma w panelu po prawej pola „Średnica” i „Otwór” (mm) oraz grubość ścianki. Wcześniej otworu nie dało się ustawić, a ścianka rosła razem z rurą.
- Przy logo „Modeler 3D” mały szary numer wersji (10 px), pobierany z CUR, widoczny cały czas. Nie zajmuje miejsca w górnym pasku.

# FIX06.41 – wydanie stabilne (zbiorczo od FIX06.29)

Od publicznej FIX06.29. Szczegóły każdej wersji pod spodem.

- Autozapis nie gubi już projektu: druga kopia w IndexedDB wraca, gdy przeglądarka odda pusty localStorage. Usunięte obiekty, „Nowy projekt" i wczytany inny projekt nie wracają ze starej kopii.
- Nowe: ekran startowy „Co chcesz dzisiaj stworzyć?", prosty widok obudowy (wymiary, zaokrąglenia, otwory, wentylacja, mocowania, uszy na śruby, ozdoby), proste okno zapisu STL/3MF z rozkładem do druku, plik nazywa się tak jak projekt.
- Kreator obudowy: ekran na pokrywie, kratka na wolnej ściance, podpórki i docisk dla płytek bez otworów, lepsza kontrola przed eksportem, poprawne położenie płytki i gniazd USB.
- Naprawy: bryła niepostawiona nie trafia do STL/zapisu/historii, wyszukiwarka narzędzi rozumie zwykłe słowa, widok nie skacze po wstawieniu kształtu.
- Program startuje z pustą sceną. Starsze projekty JSON wczytują się jak dotąd.

# FIX06.41

Na bazie FIX06.39 beta.

- Autozapis ma drugą kopię w IndexedDB: gdy przeglądarka po odświeżeniu odda pusty localStorage, projekt wraca z kopii. „Nowy projekt" nie wraca ze starej kopii. Zapisy kopii są numerowane, więc spóźniony starszy zapis nie nadpisze nowszego przy zamykaniu strony.
- Po wstawieniu kształtu z biblioteki widok nie skacze (Auto-widok nie przestawia kamery w trakcie wstawiania).

# FIX06.39

Na bazie FIX06.38 beta.

- Plik STL/3MF nazywa się tak jak projekt.
- Dodany otwór pojawia się przy przyciskach otworów i ma pola na rozmiar.
- Widok sam pokazuje całe pudełko i pokrywę w wolnej części ekranu.

# FIX06.38

Na bazie FIX06.37 beta.

- Prostsze okno zapisu STL/3MF: jedno zdanie i „Zapisz plik”; dotychczasowe listy pod „Więcej opcji”.
- Zamknięta obudowa przy zapisie jest rozkładana do druku (pokrywa obok).
- Mniej niezrozumiałych dymków przy obudowie.

# FIX06.37

Na bazie FIX06.36 beta.

- Naprawione: w prostym widoku pudełko (i wybraną płytkę) widać od razu, bez klikania „Utwórz”. „Gotowe” kończy, „Anuluj” usuwa.

# FIX06.36

Na bazie FIX06.35 beta.

- Nowe: na pustej scenie ekran „Co chcesz dzisiaj stworzyć?” (Obudowa, Panel, Własny model, otwórz projekt).

# FIX06.35

Na bazie FIX06.34 beta.

- Obudowa otwiera się w prostym widoku: wymiary, zaokrąglenia, „dodaj otwór”, wentylacja, mocowania, ozdoby.
- Nowe: uszy na śruby, przyrośnięte do korpusu.
- Dotychczasowy panel bez zmian pod „Wszystkie ustawienia” (wybór zapamiętany).

# FIX06.34

Na bazie FIX06.33 beta.

- Naprawione: wyszukiwarka narzędzi rozumie zwykłe słowa, np. „uchwyt”, „wieszak”, „powiesić” (Mocowania) albo „przycisk”, „usb”, „płytka”, „czujnik” (Obudowa).

# FIX06.33

Na bazie FIX06.32 beta.

- Naprawione: „Obrót płytki” pokazuje stronę, po której złącza naprawdę będą (ESP32, Pico, Uno pokazywały złą).
- Naprawione: gdy gniazdo USB jest głęboko za ścianką, kreator robi większy prostokątny otwór na wtyczkę.
- Naprawione: ESP32-S3 – obudowa jest szersza, żeby słupki pod śruby nie zasłaniały gniazd USB-C; dwa ograniczniki płytki ustępują wtyczkom.
- Nowe: kreator sam dodaje kratkę na powietrze na wolnej ściance (płytki bez kratki nad procesorem). Ręcznie dodana kratka też trafia na wolną ściankę.
- Naprawione: otwór przeniesiony z pokrywy na ściankę nie ląduje już poniżej dna.
- Naprawione: płytki ESP32-S3 nie da się już przesunąć w stronę gniazd (ogranicznik między nimi).
- Nowe: w kreatorze wybiera się ekran na pokrywie (w tym OLED 0,96"). Program dodaje okno i słupki i dobiera wymiary. Wymiary modułu są przykładowe i można je poprawić.
- Nowe: kontrola ostrzega, gdy ekran zderzy się z płytką.
- Naprawione: dodawanie brył z biblioteki wywracało się, gdy program startował z pustym projektem (błąd także w FIX06.29).
- Zmiana: program startuje z pustą sceną (bez dwóch przykładowych brył).

# FIX06.32

Na bazie FIX06.31 beta.

- Nowe: płytka bez otworów montażowych (ESP32) dostaje podpórki, narożniki i docisk w pokrywie. W kreatorze pole „Przytrzymaj płytkę”. Istniejące projekty się nie zmieniają.
- Nowe: kontrola przed eksportem osobno ocenia siatkę do druku i dopasowanie elektroniki: trzymanie płytki, wysokość pod pokrywą, otwory na złącza i zasięg wtyczki USB, nachodzące otwory. Czego nie sprawdza, pisze wprost.
- Nowe: kreator mówi, gdy nie dodał kratki nad procesorem.
- Naprawione: pasek podpowiedzi nie zasłania przycisków okien (np. kratki).

# FIX06.31

Na bazie FIX06.30 beta.

- Naprawione: podgląd płytki w obudowie z generatora leży na właściwej wysokości (był o pół wysokości korpusu za wysoko, np. o 11 mm), więc gniazda trafiają w otwory.
- Naprawione tym samym: „osadź płytkę” dwuklikiem stawia ją w tym samym, właściwym miejscu. Płytki osadzone wcześniej i zapisane w projekcie nie są przesuwane – osadź je ponownie dwuklikiem.
- Otwory, kołki i pliki STL bez zmian.
- Naprawione: napis lub ozdobnik w podglądzie, jeszcze niezatwierdzony, nie trafia do zapisu projektu, STL, 3MF, kontroli druku ani historii cofnij/ponów. Przy zapisie program mówi, że go pominął.
- Naprawione: pasek podpowiedzi nie zasłania już przycisków „Zatwierdź i połącz” i „Wskaż powierzchnię” – na czas okienek tekstu znika.

# FIX06.30

Na bazie FIX06.29.

- Naprawione: bryła kliknięta w bibliotece, ale jeszcze niepostawiona, nie trafia już do STL, 3MF, zapisu projektu, kopii zapasowych, autozapisu ani historii cofnij/ponów.
- Naprawione przy okazji: po wczytaniu projektu lub „Cofnij” w trakcie wstawiania kliknięcie znów stawia bryłę.
- Zmiana zachowania: niepostawiona bryła nie pojawia się na liście „Elementy” przed postawieniem.
