from pathlib import Path
from PIL import Image


def convert(path: Path, output: Path):
    image = Image.open(path).convert('L')
    result = image.point(lambda value: 255 if value >= 128 else 0, mode='1')
    result.save(output, format='PNG')


def test_result_is_binary(tmp_path):
    source = tmp_path / 'source.png'
    output = tmp_path / 'output.png'
    image = Image.new('RGB', (4, 1))
    image.putdata([(0, 0, 0), (127, 127, 127), (128, 128, 128), (255, 0, 0)])
    image.save(source)
    convert(source, output)
    values = set(Image.open(output).convert('L').getdata())
    assert values <= {0, 255}
    assert values == {0, 255}
