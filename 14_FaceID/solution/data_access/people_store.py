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
        if not consent_signed:
            raise ConsentError("no photos without a signed consent")
        if not NAME.fullmatch(name):
            raise ValueError("name: lowercase letters, digits and _ only")
        if len(faces) != PHOTOS:
            raise ValueError(f"exactly {PHOTOS} photos are needed, got {len(faces)}")
        if name in self.people.names():
            raise ValueError(f"{name} already exists")
        person = self.folder / name
        person.mkdir(parents=True)
        for i, face in enumerate(faces, 1):
            cv2.imwrite(str(person / f"{i:02d}.png"), face)
        self.people.add(name, "consented", PHOTOS, time.strftime("%Y-%m-%d"))

    def delete(self, name):
        """The photos and the row go together. The model must be trained again."""
        self.people.delete(name)
        shutil.rmtree(self.folder / name, ignore_errors=True)
