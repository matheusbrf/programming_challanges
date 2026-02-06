import io
import os
from typing import Generator


def last_lines(filename: str, buffer_size: int = io.DEFAULT_BUFFER_SIZE) -> Generator[str, None, None]:

    with open(filename, 'rb') as file:
        file.seek(0, os.SEEK_END)
        file_size = file.tell()

        # leftover bytes from previous block (may hold an incomplete line)
        leftover = b''
        position = file_size

        while position > 0:
            read_size = min(buffer_size, position)
            position -= read_size

            file.seek(position)

            block = file.read(read_size)
            data = block + leftover

            # normalize CRLF to LF and split into lines
            lines = data.replace(b'\r\n', b'\n').split(b'\n')

            leftover = lines[0]

            for line in reversed(lines[1:]):
                yield (line + b'\n').decode('utf-8')

        # after loop, yield any remaining data (first line of file)
        if leftover:
            yield (leftover + b'\n').decode('utf-8')


if __name__ == "__main__":
    for line in last_lines('arquivo.txt', 20):
        print(line, end='')

    lines = last_lines('arquivo.txt')
    print(next(lines), end='')
    print(next(lines), end='')
    print(next(lines), end='')