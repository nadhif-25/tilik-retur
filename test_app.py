from streamlit.testing.v1 import AppTest
from pathlib import Path
at=AppTest.from_file(str(Path(__file__).with_name('app.py')),default_timeout=60).run()
assert not at.exception, at.exception
for i in [0,1]:
    at.radio[0].set_value(['Tanpa keluhan','Kontak berulang'][i]).run()
    at.button[0].click().run()
    assert not at.exception,at.exception
    msg=list(at.success)+list(at.warning)
    assert len(msg)==1
    print('Hasil demo',i,msg[0].value)
print('AppTest lulus pada kedua contoh.')