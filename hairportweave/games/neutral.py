"""A hairstyle, whatever game it comes from. A reader fills this; fit.py puts it on a head of FFXIV."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Part:
    """P, N: points and normals in metres, Y up, face towards +Z. UV: 0 to 1, from the top of the picture. T: triangles. bones, W: names of FFXIV and weights."""
    P: np.ndarray; N: np.ndarray; UV: np.ndarray; T: np.ndarray; bones: tuple; W: np.ndarray


@dataclass
class Hair:
    """picture: RGBA, strands with their opacity."""
    name: str; parts: list; picture: np.ndarray
