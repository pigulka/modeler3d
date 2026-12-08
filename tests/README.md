# Testy Modeler3D

    pip install -r tests/requirements.txt
    python -m playwright install chromium
    python -m pytest            # ok. 13 minut

Inny plik programu: `APP_HTML=/sciezka/Modeler3D.html python -m pytest`.
Zrzuty ekranu po każdym teście w przeglądarce: `reports/screens/`.
Wzorzec kontrolek (tylko po świadomej zmianie interfejsu): `UPDATE_BASELINE=1 python -m pytest tests/test_interfejs.py`.
Na Linuksie bez biblioteki OpenGL: `sudo apt-get install libopengl0`.
