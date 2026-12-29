"""Sphinx documentation configuration file."""

import os
import pathlib
import shutil
from datetime import datetime

import sphinx
from ansys_sphinx_theme import get_version_match
from sphinx.util import logging
from sphinx.util.display import status_iterator

# Project information
project = "pyworkbench-examples"
copyright = f"(c) {datetime.now().year} ANSYS, Inc. All rights reserved"
author = "ANSYS, Inc."

# Read version from VERSION file in base root directory
source_dir = pathlib.Path(__file__).parent.resolve().absolute()
version_file = source_dir / "../../VERSION"
with open(str(version_file), "r") as file:
    __version__ = file.read().splitlines()[0]
release = version = __version__

cname = os.getenv("DOCUMENTATION_CNAME", "docs.pyansys.com")

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

# Sphinx extensions
extensions = [
    "sphinx_copybutton",
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx_design",
    "sphinx_jinja",
    "sphinx_gallery.gen_gallery",
    "numpydoc",
    "myst_parser",
]


templates_path = ['_templates']
exclude_examples = ["grantami-integration", "pymechanical-integration", "cyclic-symmetry-analysis", "pyfluent-workflow", "ansys-aedt-workflow", "ansys-fluent-workflow", "axisymmetric-rotor", "cooled-turbine-blade", "logging"]

exclude_patterns = [
    "conf.py",
    "examples/**/scripts/*.py",
    "examples/grantami-integration/*",
    "examples/logging/alternative_target_dir/*.py",
    "examples/pyfluent-mixing-elbow/*",
]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}


# -- Options for HTML output -------------------------------------------------

# Select desired logo, theme, and declare the html title
html_theme = "ansys_sphinx_theme"
html_short_title = html_title = "PyWorkbench Examples"

# specify the location of your github repo
html_theme_options = {
    "github_url": "https://github.com/ansys/pyworkbench-examples",
    "show_prev_next": True,
    "show_breadcrumbs": True,
    "additional_breadcrumbs": [
        ("PyAnsys", "https://docs.pyansys.com/"),
        ("PyWorkbench", "https://workbench.docs.pyansys.com/"),
    ],
    "switcher": {
        "json_url": f"https://{cname}/versions.json",
        "version_match": get_version_match(version),
    },
    "logo" : "pyansys",
}

html_static_path = ["_static"]
html_css_files = [
    "css/custom.css"
]

sphinx_gallery_conf = {
     'examples_dirs': ['../../basic-examples', '../../advanced-examples'], # path to the examples
     'gallery_dirs': ['_generated_basic', '_generated_advanced'],          # path to generated output
     'plot_gallery': 'False',                                              # build doc w/out running scripts
     'only_warn_on_example_error': True,                                   # doc build survives script error
}
