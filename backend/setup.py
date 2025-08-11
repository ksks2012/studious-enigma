#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from setuptools import setup  # pylint: disable=import-error
from setuptools import find_packages

setup(name="studious-enigma",
		version="0.0.1",
		description="",
		packages=find_packages(),
		install_requires=[
            "fastapi>=0.116.1, <=1.0.0",
            "networkx>=3.1, <=4.0.0",
            "uvicorn>=0.35.0, <=1.0.0",
            "geopandas>=1.1.1, <=2.0.0",
        ],
		entry_points={
		},
		classifiers=[
				"Development Status :: 3 - Alpha",
				"Intended Audience :: Developers",
				"Operating System :: POSIX",
				"Programming Language :: Python :: 3.12.3",
		],
		)

# vim: tabstop=4 shiftwidth=4