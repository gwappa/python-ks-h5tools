# MIT License
#
# Copyright (c) 2024 Keisuke Sehara
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

from pathlib import Path
from typing import Union
import os
import io

import h5py as h5

PathLike = Union[str, Path]
HDFParent = Union[h5.File, h5.Group]
HDFEntry  = Union[HDFParent, h5.Dataset]


def format_base(entry: HDFEntry, head=''):
    name = os.path.split(entry.name)[-1]
    if len(name) == 0:  # root
        name = "/"
    trail = ''
    attrs = tuple(k for k in entry.attrs.keys())
    if len(attrs) > 0:
        attrs = '/'.join(attrs)
        trail = f" ({attrs})"
    return f"{head}{name}{trail}"


def format_dataset(entry: h5.Dataset, head=''):
    head = format_base(entry, head=head)
    dims = 'x'.join(str(s) for s in entry.shape)
    dtype = str(entry.dtype)
    return f"{head} -- Dataset ({dims} {dtype})"


def format_group(entry: HDFParent, head=''):
    buf = io.StringIO()
    print(format_base(entry, head=head), file=buf)
    keys = tuple(entry.keys())
    head = head.replace("├", "│").replace("└", " ")
    for i, key in enumerate(keys):
        child = entry[key]
        head_ = (head + "└ ") if (i == len(keys) - 1) else (head + "├ ")
        if isinstance(child, h5.Dataset):
            print(format_dataset(child, head=head_), file=buf)
        else:
            print(format_group(child, head=head_), file=buf)
    return buf.getvalue()[:-1]


def describe(h5path: PathLike):
    with h5.File(h5path, 'r') as src:
        print(format_group(src))
