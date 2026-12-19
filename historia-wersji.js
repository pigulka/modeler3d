(() => {
    const lista = document.querySelector('#co-nowego ol.log');
    const archiwum = document.querySelector('#co-nowego details.older');

    if (!lista || !archiwum) return;

    // Zachowaj pięć najnowszych wydań na stronie.
    const wydania = Array.from(lista.children)
        .filter(el => el.tagName === 'LI');

    const starsze = wydania.slice(5);
    const podsumowanie = archiwum.querySelector('summary');

    if (!podsumowanie) return;

    // Zachowaj również istniejące najstarsze wydania.
    const liczbaStarszych = archiwum.querySelectorAll('.log-s > li').length;

    lista.after(archiwum);

    // Przenieś starsze wpisy do rozwijanego archiwum.
    const listaArchiwalna = document.createElement('ol');
    listaArchiwalna.className = 'log';
    listaArchiwalna.style.marginTop = '14px';

    starsze.forEach(wydanie => listaArchiwalna.appendChild(wydanie));
    podsumowanie.after(listaArchiwalna);

    podsumowanie.textContent =
        `Archiwalne wydania (${starsze.length + liczbaStarszych})`;

    archiwum.open = false;
})();
