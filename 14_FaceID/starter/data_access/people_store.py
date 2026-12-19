"""Add and delete photographed people: photos on disk + a row in the database. Consent first."""
import re
import shutil
import time
from pathlib import Path

import cv2

PHOTOS = 10
NAME = re.compile(r"[a-z][a-z0-9_]{1,30}")


class ConsentError(Exception):
    pass


class PeopleStore:
    def __init__(self, people, folder):
        self.people = people
        self.folder = Path(folder)

    def add(self, name, consent_signed, faces):
        """faces = 10 grey 64 x 64 pictures (already cut by the FaceCropper)."""
        raise NotImplementedError("stage 5")

    def delete(self, name):
        """The photos and the row go together. The model must be trained again."""
        raise NotImplementedError("stage 5")
