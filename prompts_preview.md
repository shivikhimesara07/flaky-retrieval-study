# Prompt preview


---

## python-fs__test_mkdir__2::mkdir::N

````text
You are writing unit tests for the Python project chaosmail/python-fs.

Function under test: `mkdir` in `fs/fs.py`
Import it with: `from fs.fs import mkdir`

```python
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)
```

Write pytest unit tests for `mkdir`.
- The tests will be saved as `fs/tests/test_gen_mkdir_N.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## python-fs__test_mkdir__2::mkdir::F

````text
You are writing unit tests for the Python project chaosmail/python-fs.

Function under test: `mkdir` in `fs/fs.py`
Import it with: `from fs.fs import mkdir`

```python
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os.path
import fs
import unittest
from .setup import *

def test_mkdir():

    dir_name = "foo"
    path = os.path.join(TEST_DIR, dir_name)

    if (os.path.exists(path)):
        raise ValueError("Directory %s already exists!" % path)

    fs.mkdir(path)

    assert os.path.exists(path) is True
```

Write pytest unit tests for `mkdir`.
- The tests will be saved as `fs/tests/test_gen_mkdir_F.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## python-fs__test_mkdir__2::mkdir::X

````text
You are writing unit tests for the Python project chaosmail/python-fs.

Function under test: `mkdir` in `fs/fs.py`
Import it with: `from fs.fs import mkdir`

```python
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os.path
import pytest
import fs
import unittest
from .setup import *

def test_mkdir():

    dir_name = "foo"
    path = os.path.join(TEST_DIR, dir_name)

    if (os.path.exists(path)):
        raise ValueError("Directory %s already exists!" % path)

    fs.mkdir(path)

    assert os.path.exists(path) is True
    os.rmdir(path)
```

Write pytest unit tests for `mkdir`.
- The tests will be saved as `fs/tests/test_gen_mkdir_X.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## python-fs__test_mkdir__2::mkdir::FX

````text
You are writing unit tests for the Python project chaosmail/python-fs.

Function under test: `mkdir` in `fs/fs.py`
Import it with: `from fs.fs import mkdir`

```python
def mkdir(path, recursive=True, **kwargs):
    """Unix equivalent *mkdir*"""
    import os
    if recursive:
        os.makedirs(path, **kwargs)
    else:
        os.mkdir(path, **kwargs)
```

Here is an existing test from this project's test suite, shown before and after a developer fixed it, to show how tests are written in this project:

Before the fix:
```python
import os.path
import fs
import unittest
from .setup import *

def test_mkdir():

    dir_name = "foo"
    path = os.path.join(TEST_DIR, dir_name)

    if (os.path.exists(path)):
        raise ValueError("Directory %s already exists!" % path)

    fs.mkdir(path)

    assert os.path.exists(path) is True
```

After the fix:
```python
import os.path
import pytest
import fs
import unittest
from .setup import *

def test_mkdir():

    dir_name = "foo"
    path = os.path.join(TEST_DIR, dir_name)

    if (os.path.exists(path)):
        raise ValueError("Directory %s already exists!" % path)

    fs.mkdir(path)

    assert os.path.exists(path) is True
    os.rmdir(path)
```

Write pytest unit tests for `mkdir`.
- The tests will be saved as `fs/tests/test_gen_mkdir_FX.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## PyPDFForm__test_register_font_and_is_registered__7::Font.register_font::N

````text
You are writing unit tests for the Python project chinapandaman/PyPDFForm.

Function under test: `Font.register_font` in `PyPDFForm/core/font.py`
Import it with: `from PyPDFForm.core.font import Font`

It is a method of `class Font:`

```python
@staticmethod
def register_font(font_name: str, ttf_stream: bytes) -> bool:
    """Registers a font from a ttf file stream."""

    buff = BytesIO()
    buff.write(ttf_stream)
    buff.seek(0)

    try:
        pdfmetrics.registerFont(TTFont(name=font_name, filename=buff))
        result = True
    except TTFError:
        result = False

    buff.close()
    return result
```

Write pytest unit tests for `Font.register_font`.
- The tests will be saved as `tests/unit/test_gen_Font_register_font_N.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## PyPDFForm__test_register_font_and_is_registered__7::Font.register_font::F

````text
You are writing unit tests for the Python project chinapandaman/PyPDFForm.

Function under test: `Font.register_font` in `PyPDFForm/core/font.py`
Import it with: `from PyPDFForm.core.font import Font`

It is a method of `class Font:`

```python
@staticmethod
def register_font(font_name: str, ttf_stream: bytes) -> bool:
    """Registers a font from a ttf file stream."""

    buff = BytesIO()
    buff.write(ttf_stream)
    buff.seek(0)

    try:
        pdfmetrics.registerFont(TTFont(name=font_name, filename=buff))
        result = True
    except TTFError:
        result = False

    buff.close()
    return result
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os
import pytest
from PyPDFForm.core.font import Font as FontCore

@pytest.fixture
def font_samples():
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

def test_register_font_and_is_registered(font_samples):
    assert not FontCore().is_registered("LiberationSerif")

    with open(os.path.join(font_samples, "LiberationSerif-Regular.ttf"), "rb+") as f:
        FontCore().register_font("LiberationSerif", f.read())

        assert FontCore().is_registered("LiberationSerif")
```

Write pytest unit tests for `Font.register_font`.
- The tests will be saved as `tests/unit/test_gen_Font_register_font_F.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## PyPDFForm__test_register_font_and_is_registered__7::Font.register_font::X

````text
You are writing unit tests for the Python project chinapandaman/PyPDFForm.

Function under test: `Font.register_font` in `PyPDFForm/core/font.py`
Import it with: `from PyPDFForm.core.font import Font`

It is a method of `class Font:`

```python
@staticmethod
def register_font(font_name: str, ttf_stream: bytes) -> bool:
    """Registers a font from a ttf file stream."""

    buff = BytesIO()
    buff.write(ttf_stream)
    buff.seek(0)

    try:
        pdfmetrics.registerFont(TTFont(name=font_name, filename=buff))
        result = True
    except TTFError:
        result = False

    buff.close()
    return result
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os
import pytest
from PyPDFForm.core.font import Font as FontCore

@pytest.fixture
def font_samples():
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

def test_register_font_and_is_registered(font_samples):
    with open(os.path.join(font_samples, "LiberationSerif-Regular.ttf"), "rb+") as f:
        FontCore().register_font("LiberationSerif", f.read())

        assert FontCore().is_registered("LiberationSerif")
```

Write pytest unit tests for `Font.register_font`.
- The tests will be saved as `tests/unit/test_gen_Font_register_font_X.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## PyPDFForm__test_register_font_and_is_registered__7::Font.register_font::FX

````text
You are writing unit tests for the Python project chinapandaman/PyPDFForm.

Function under test: `Font.register_font` in `PyPDFForm/core/font.py`
Import it with: `from PyPDFForm.core.font import Font`

It is a method of `class Font:`

```python
@staticmethod
def register_font(font_name: str, ttf_stream: bytes) -> bool:
    """Registers a font from a ttf file stream."""

    buff = BytesIO()
    buff.write(ttf_stream)
    buff.seek(0)

    try:
        pdfmetrics.registerFont(TTFont(name=font_name, filename=buff))
        result = True
    except TTFError:
        result = False

    buff.close()
    return result
```

Here is an existing test from this project's test suite, shown before and after a developer fixed it, to show how tests are written in this project:

Before the fix:
```python
import os
import pytest
from PyPDFForm.core.font import Font as FontCore

@pytest.fixture
def font_samples():
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

def test_register_font_and_is_registered(font_samples):
    assert not FontCore().is_registered("LiberationSerif")

    with open(os.path.join(font_samples, "LiberationSerif-Regular.ttf"), "rb+") as f:
        FontCore().register_font("LiberationSerif", f.read())

        assert FontCore().is_registered("LiberationSerif")
```

After the fix:
```python
import os
import pytest
from PyPDFForm.core.font import Font as FontCore

@pytest.fixture
def font_samples():
    return os.path.join(os.path.dirname(__file__), "..", "..", "font_samples")

def test_register_font_and_is_registered(font_samples):
    with open(os.path.join(font_samples, "LiberationSerif-Regular.ttf"), "rb+") as f:
        FontCore().register_font("LiberationSerif", f.read())

        assert FontCore().is_registered("LiberationSerif")
```

Write pytest unit tests for `Font.register_font`.
- The tests will be saved as `tests/unit/test_gen_Font_register_font_FX.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## ljson__test_unique_check__8::Table.additem::N

````text
You are writing unit tests for the Python project daknuett/ljson.

Function under test: `Table.additem` in `ljson/base/mem.py`
Import it with: `from ljson.base.mem import Table`

It is a method of the class below (its constructor is shown for context):

```python
class Table(LjsonTable):
    def __init__(self, header, rows):
    	self.header = header
    	self.rows = rows
    	self._index = 0
```

The method:

```python
def additem(self, row):
	for k, v in row.items():
		self.header.check_data(k, v)
		if("unique" in self.header.descriptor[k]["modifiers"]):
			# check if the value is unique
			values = [r[k] for r in self.rows]
			if(v in values):
				raise ValueError("Value {} is not unique: {}".format(k, v))
	self.rows.append(row)
```

Write pytest unit tests for `Table.additem`.
- The tests will be saved as `test/test_gen_Table_additem_N.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## ljson__test_unique_check__8::Table.additem::F

````text
You are writing unit tests for the Python project daknuett/ljson.

Function under test: `Table.additem` in `ljson/base/mem.py`
Import it with: `from ljson.base.mem import Table`

It is a method of the class below (its constructor is shown for context):

```python
class Table(LjsonTable):
    def __init__(self, header, rows):
    	self.header = header
    	self.rows = rows
    	self._index = 0
```

The method:

```python
def additem(self, row):
	for k, v in row.items():
		self.header.check_data(k, v)
		if("unique" in self.header.descriptor[k]["modifiers"]):
			# check if the value is unique
			values = [r[k] for r in self.rows]
			if(v in values):
				raise ValueError("Value {} is not unique: {}".format(k, v))
	self.rows.append(row)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import ljson.base.mem
import ljson.base.generic
from .data import data, header_descriptor, item_meg

def test_unique_check():
	import copy
	header_descriptor_ = copy.copy(header_descriptor)
	header_descriptor_["name"]["modifiers"] = ["unique"]
	header = ljson.base.generic.Header(header_descriptor_)
	table = ljson.base.mem.Table(header, data)

	table.additem(item_meg)

	import pytest

	with pytest.raises(ValueError):
		table.additem({"age": 12, "name": "chris",
				"lname": "griffin"})
```

Write pytest unit tests for `Table.additem`.
- The tests will be saved as `test/test_gen_Table_additem_F.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## ljson__test_unique_check__8::Table.additem::X

````text
You are writing unit tests for the Python project daknuett/ljson.

Function under test: `Table.additem` in `ljson/base/mem.py`
Import it with: `from ljson.base.mem import Table`

It is a method of the class below (its constructor is shown for context):

```python
class Table(LjsonTable):
    def __init__(self, header, rows):
    	self.header = header
    	self.rows = rows
    	self._index = 0
```

The method:

```python
def additem(self, row):
	for k, v in row.items():
		self.header.check_data(k, v)
		if("unique" in self.header.descriptor[k]["modifiers"]):
			# check if the value is unique
			values = [r[k] for r in self.rows]
			if(v in values):
				raise ValueError("Value {} is not unique: {}".format(k, v))
	self.rows.append(row)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import ljson.base.mem
import ljson.base.generic
from .data import data, header_descriptor, item_meg

def test_unique_check():
	import copy
	data_ = copy.copy(data)
	header_descriptor_ = copy.copy(header_descriptor)
	header_descriptor_["name"]["modifiers"] = ["unique"]
	header = ljson.base.generic.Header(header_descriptor_)
	table = ljson.base.mem.Table(header, data_)

	table.additem(item_meg)

	import pytest

	with pytest.raises(ValueError):
		table.additem({"age": 12, "name": "chris",
				"lname": "griffin"})
```

Write pytest unit tests for `Table.additem`.
- The tests will be saved as `test/test_gen_Table_additem_X.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## ljson__test_unique_check__8::Table.additem::FX

````text
You are writing unit tests for the Python project daknuett/ljson.

Function under test: `Table.additem` in `ljson/base/mem.py`
Import it with: `from ljson.base.mem import Table`

It is a method of the class below (its constructor is shown for context):

```python
class Table(LjsonTable):
    def __init__(self, header, rows):
    	self.header = header
    	self.rows = rows
    	self._index = 0
```

The method:

```python
def additem(self, row):
	for k, v in row.items():
		self.header.check_data(k, v)
		if("unique" in self.header.descriptor[k]["modifiers"]):
			# check if the value is unique
			values = [r[k] for r in self.rows]
			if(v in values):
				raise ValueError("Value {} is not unique: {}".format(k, v))
	self.rows.append(row)
```

Here is an existing test from this project's test suite, shown before and after a developer fixed it, to show how tests are written in this project:

Before the fix:
```python
import ljson.base.mem
import ljson.base.generic
from .data import data, header_descriptor, item_meg

def test_unique_check():
	import copy
	header_descriptor_ = copy.copy(header_descriptor)
	header_descriptor_["name"]["modifiers"] = ["unique"]
	header = ljson.base.generic.Header(header_descriptor_)
	table = ljson.base.mem.Table(header, data)

	table.additem(item_meg)

	import pytest

	with pytest.raises(ValueError):
		table.additem({"age": 12, "name": "chris",
				"lname": "griffin"})
```

After the fix:
```python
import ljson.base.mem
import ljson.base.generic
from .data import data, header_descriptor, item_meg

def test_unique_check():
	import copy
	data_ = copy.copy(data)
	header_descriptor_ = copy.copy(header_descriptor)
	header_descriptor_["name"]["modifiers"] = ["unique"]
	header = ljson.base.generic.Header(header_descriptor_)
	table = ljson.base.mem.Table(header, data_)

	table.additem(item_meg)

	import pytest

	with pytest.raises(ValueError):
		table.additem({"age": 12, "name": "chris",
				"lname": "griffin"})
```

Write pytest unit tests for `Table.additem`.
- The tests will be saved as `test/test_gen_Table_additem_FX.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## parso__test_permission_error__9::parse::N

````text
You are writing unit tests for the Python project davidhalter/parso.

Function under test: `parse` in `parso/__init__.py`
Import it with: `from parso import parse`

```python
def parse(code=None, **kwargs):
    """
    A utility function to avoid loading grammars.
    Params are documented in :py:meth:`parso.Grammar.parse`.

    :param str version: The version used by :py:func:`parso.load_grammar`.
    """
    version = kwargs.pop('version', None)
    grammar = load_grammar(version=version)
    return grammar.parse(code, **kwargs)
```

Write pytest unit tests for `parse`.
- The tests will be saved as `test/test_gen_parse_N.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## parso__test_permission_error__9::parse::F

````text
You are writing unit tests for the Python project davidhalter/parso.

Function under test: `parse` in `parso/__init__.py`
Import it with: `from parso import parse`

```python
def parse(code=None, **kwargs):
    """
    A utility function to avoid loading grammars.
    Params are documented in :py:meth:`parso.Grammar.parse`.

    :param str version: The version used by :py:func:`parso.load_grammar`.
    """
    version = kwargs.pop('version', None)
    grammar = load_grammar(version=version)
    return grammar.parse(code, **kwargs)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os
import pytest
import time
from pathlib import Path
from parso.cache import (_CACHED_FILE_MAXIMUM_SURVIVAL, _VERSION_TAG,
                         _get_cache_clear_lock_path, _get_hashed_path,
                         _load_from_file_system, _NodeCacheItem,
                         _remove_cache_and_update_lock, _save_to_file_system,
                         load_module, parser_cache, try_to_save_module)
from parso._compatibility import is_pypy
from parso import load_grammar
from parso import cache
from parso import file_io
from parso import parse

skip_pypy = pytest.mark.skipif(
    is_pypy,
    reason="pickling in pypy is slow, since we don't pickle,"
           "we never go into path of auto-collecting garbage"
)

@skip_pypy
def test_permission_error(monkeypatch):
    def save(*args, **kwargs):
        nonlocal was_called
        was_called = True
        raise PermissionError

    was_called = False

    monkeypatch.setattr(cache, '_save_to_file_system', save)
    with pytest.warns(Warning):
        parse(path=__file__, cache=True, diff_cache=True)
    assert was_called
```

Write pytest unit tests for `parse`.
- The tests will be saved as `test/test_gen_parse_F.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## parso__test_permission_error__9::parse::X

````text
You are writing unit tests for the Python project davidhalter/parso.

Function under test: `parse` in `parso/__init__.py`
Import it with: `from parso import parse`

```python
def parse(code=None, **kwargs):
    """
    A utility function to avoid loading grammars.
    Params are documented in :py:meth:`parso.Grammar.parse`.

    :param str version: The version used by :py:func:`parso.load_grammar`.
    """
    version = kwargs.pop('version', None)
    grammar = load_grammar(version=version)
    return grammar.parse(code, **kwargs)
```

Here is an existing test from this project's test suite, to show how tests are written in this project:

```python
import os
import pytest
import time
from pathlib import Path
from parso.cache import (_CACHED_FILE_MAXIMUM_SURVIVAL, _VERSION_TAG,
                         _get_cache_clear_lock_path, _get_hashed_path,
                         _load_from_file_system, _NodeCacheItem,
                         _remove_cache_and_update_lock, _save_to_file_system,
                         load_module, parser_cache, try_to_save_module)
from parso._compatibility import is_pypy
from parso import load_grammar
from parso import cache
from parso import file_io
from parso import parse

skip_pypy = pytest.mark.skipif(
    is_pypy,
    reason="pickling in pypy is slow, since we don't pickle,"
           "we never go into path of auto-collecting garbage"
)

@skip_pypy
def test_permission_error(monkeypatch):
    def save(*args, **kwargs):
        nonlocal was_called
        was_called = True
        raise PermissionError

    was_called = False

    monkeypatch.setattr(cache, '_save_to_file_system', save)
    try:
        with pytest.warns(Warning):
            parse(path=__file__, cache=True, diff_cache=True)
        assert was_called
    finally:
        parser_cache.clear()
```

Write pytest unit tests for `parse`.
- The tests will be saved as `test/test_gen_parse_X.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````

---

## parso__test_permission_error__9::parse::FX

````text
You are writing unit tests for the Python project davidhalter/parso.

Function under test: `parse` in `parso/__init__.py`
Import it with: `from parso import parse`

```python
def parse(code=None, **kwargs):
    """
    A utility function to avoid loading grammars.
    Params are documented in :py:meth:`parso.Grammar.parse`.

    :param str version: The version used by :py:func:`parso.load_grammar`.
    """
    version = kwargs.pop('version', None)
    grammar = load_grammar(version=version)
    return grammar.parse(code, **kwargs)
```

Here is an existing test from this project's test suite, shown before and after a developer fixed it, to show how tests are written in this project:

Before the fix:
```python
import os
import pytest
import time
from pathlib import Path
from parso.cache import (_CACHED_FILE_MAXIMUM_SURVIVAL, _VERSION_TAG,
                         _get_cache_clear_lock_path, _get_hashed_path,
                         _load_from_file_system, _NodeCacheItem,
                         _remove_cache_and_update_lock, _save_to_file_system,
                         load_module, parser_cache, try_to_save_module)
from parso._compatibility import is_pypy
from parso import load_grammar
from parso import cache
from parso import file_io
from parso import parse

skip_pypy = pytest.mark.skipif(
    is_pypy,
    reason="pickling in pypy is slow, since we don't pickle,"
           "we never go into path of auto-collecting garbage"
)

@skip_pypy
def test_permission_error(monkeypatch):
    def save(*args, **kwargs):
        nonlocal was_called
        was_called = True
        raise PermissionError

    was_called = False

    monkeypatch.setattr(cache, '_save_to_file_system', save)
    with pytest.warns(Warning):
        parse(path=__file__, cache=True, diff_cache=True)
    assert was_called
```

After the fix:
```python
import os
import pytest
import time
from pathlib import Path
from parso.cache import (_CACHED_FILE_MAXIMUM_SURVIVAL, _VERSION_TAG,
                         _get_cache_clear_lock_path, _get_hashed_path,
                         _load_from_file_system, _NodeCacheItem,
                         _remove_cache_and_update_lock, _save_to_file_system,
                         load_module, parser_cache, try_to_save_module)
from parso._compatibility import is_pypy
from parso import load_grammar
from parso import cache
from parso import file_io
from parso import parse

skip_pypy = pytest.mark.skipif(
    is_pypy,
    reason="pickling in pypy is slow, since we don't pickle,"
           "we never go into path of auto-collecting garbage"
)

@skip_pypy
def test_permission_error(monkeypatch):
    def save(*args, **kwargs):
        nonlocal was_called
        was_called = True
        raise PermissionError

    was_called = False

    monkeypatch.setattr(cache, '_save_to_file_system', save)
    try:
        with pytest.warns(Warning):
            parse(path=__file__, cache=True, diff_cache=True)
        assert was_called
    finally:
        parser_cache.clear()
```

Write pytest unit tests for `parse`.
- The tests will be saved as `test/test_gen_parse_FX.py` and run with pytest from the project root.
- Include every import the tests need.
- Return only the test code, in a single ```python code block.
````
