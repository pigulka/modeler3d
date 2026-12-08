# FIX06.32 beta (wersja testowa, nieopublikowana)

Na bazie FIX06.31 beta.

- Nowe: płytka bez otworów montażowych (ESP32) dostaje podpórki, narożniki i docisk w pokrywie. W kreatorze pole „Przytrzymaj płytkę”. Istniejące projekty się nie zmieniają.
- Nowe: kontrola przed eksportem osobno ocenia siatkę do druku i dopasowanie elektroniki: trzymanie płytki, wysokość pod pokrywą, otwory na złącza i zasięg wtyczki USB, nachodzące otwory. Czego nie sprawdza, pisze wprost.
- Nowe: kreator mówi, gdy nie dodał kratki nad procesorem.
- Naprawione: pasek podpowiedzi nie zasłania przycisków okien (np. kratki).

# FIX06.31 beta (wersja testowa, nieopublikowana)

Na bazie FIX06.30 beta.

- Naprawione: podgląd płytki w obudowie z generatora leży na właściwej wysokości (był o pół wysokości korpusu za wysoko, np. o 11 mm), więc gniazda trafiają w otwory.
- Naprawione tym samym: „osadź płytkę” dwuklikiem stawia ją w tym samym, właściwym miejscu. Płytki osadzone wcześniej i zapisane w projekcie nie są przesuwane – osadź je ponownie dwuklikiem.
- Otwory, kołki i pliki STL bez zmian.
- Naprawione: napis lub ozdobnik w podglądzie, jeszcze niezatwierdzony, nie trafia do zapisu projektu, STL, 3MF, kontroli druku ani historii cofnij/ponów. Przy zapisie program mówi, że go pominął.
- Naprawione: pasek podpowiedzi nie zasłania już przycisków „Zatwierdź i połącz” i „Wskaż powierzchnię” – na czas okienek tekstu znika.

# FIX06.30 beta (wersja testowa, nieopublikowana)

Na bazie FIX06.29.

- Naprawione: bryła kliknięta w bibliotece, ale jeszcze niepostawiona, nie trafia już do STL, 3MF, zapisu projektu, kopii zapasowych, autozapisu ani historii cofnij/ponów.
- Naprawione przy okazji: po wczytaniu projektu lub „Cofnij” w trakcie wstawiania kliknięcie znów stawia bryłę.
- Zmiana zachowania: niepostawiona bryła nie pojawia się na liście „Elementy” przed postawieniem.
