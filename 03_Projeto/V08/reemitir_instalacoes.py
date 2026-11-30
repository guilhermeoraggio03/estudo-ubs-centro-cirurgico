"""Reemite a série 11–13 a partir da geometria e do cadastro de pontos V08."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'V06'


def main():
    destino = HERE / 'base_instalacoes'
    destino.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp)
        script = (BASE / 'pranchas.py').read_text(encoding='utf8')
        script = script.replace('V06 • Norte', 'V08 • Norte')
        script = script.replace("  def leaf_arc(hx,hy,angle0,angle1,r):",
                                "  if p['codigo'] in ('D74','D77'): d.text(x+4,y+8,p['codigo'],6,'#344A50')\n"
                                "  def leaf_arc(hx,hy,angle0,angle1,r):")
        (pasta / 'pranchas.py').write_text(script, encoding='utf8')
        shutil.copy2(BASE / 'suplementos.py', pasta / 'suplementos.py')
        subprocess.run([sys.executable, str(pasta / 'pranchas.py'), str(HERE / 'dados.json'),
                        '--out', str(pasta)], check=True)
        for folha in (pasta / 'pranchas').iterdir():
            if folha.name.startswith(('11_', '12_', '13_')):
                shutil.copy2(folha, destino / folha.name)


if __name__ == '__main__':
    main()
