"""
utilities to read and write files
"""

import asyncio
from pathlib import Path
from shutil import rmtree
from json import loads, dumps
from yaml import safe_load, safe_dump


async def read_file(path: str) -> str:
    """Read a file

    :param path: path to file

    :returns: The contents of the file

    :raises FileNotFoundError: if file not found
    """
    this_path = Path(path).resolve()

    if not this_path.is_file():
        raise FileNotFoundError(f"file not found: '{this_path.as_posix()}'")

    data = await asyncio.to_thread(this_path.read_text, encoding="utf-8")

    return data


async def read_yaml_file(path: str) -> dict | list[dict]:
    """Read a YAML file

    :param path: path to file

    :returns: The contents of the file

    :raises FileNotFoundError: if file not found
    """
    this_path = Path(path).resolve()

    if not this_path.is_file():
        raise FileNotFoundError(f"file not found: '{this_path.as_posix()}'")

    data = await asyncio.to_thread(safe_load, stream=this_path.read_text(encoding="utf-8"))

    return data


async def write_yaml_file(path: str, data: dict | list[dict], check: bool = True) -> str:
    """Write a YAML file

    :param path: path to file
    :param data: data to write
    :param check: check if file exists default: True

    :return: path to file
    """
    this_path = Path(path).resolve()

    if check:
        if this_path.is_file():
            raise FileNotFoundError(f"file already exists: '{this_path.as_posix()}'")

    yaml_data = await asyncio.to_thread(safe_dump, data=data, sort_keys=False)

    await asyncio.to_thread(this_path.write_text, data=yaml_data, encoding="utf-8")

    return this_path.as_posix()


async def read_json_file(path: str) -> dict | list[dict]:
    """Read a JSON file

    :param path: path to file

    :returns: The contents of the file

    :raises FileNotFoundError: if file not found
    """
    this_path = Path(path).resolve()

    if not this_path.is_file():
        raise FileNotFoundError(f"file not found: '{this_path.as_posix()}'")

    json_data = await asyncio.to_thread(this_path.read_text, encoding="utf-8")

    data = await asyncio.to_thread(loads, s=json_data)

    return data


async def write_json_file(path: str, data: list | list[dict], check: bool = True) -> str:
    """Write a JSON file

    :param path: path to file
    :param data: data to write
    :param check: check if file exists default: True

    :return: path to file
    """
    this_path = Path(path).resolve()

    if check:
        if this_path.is_file():
            raise FileNotFoundError(f"file already exists: '{this_path.as_posix()}'")

    json_data = await asyncio.to_thread(dumps, data)

    await asyncio.to_thread(this_path.write_text, data=json_data, encoding="utf-8")

    return this_path.as_posix()
