# Copyright (C) 2023 - 2026 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
# SPDX-License-Identifier: MIT
#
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

r"""
Workbench Fluent workflow
-------------------------

This examples utilizes Workbench script, Fluent TUI journal files to set up and solve Fluent simulation.
"""
#%%
# This example sets up and solves a three-dimensional turbulent fluid flow and heat transfer problem in a mixing elbow, which is common in piping systems in power plants and process industries. Predicting the flow field and temperature field in the area of the mixing region is important to designing the junction properly.
#
# Problem description:
#    A cold fluid at 20 deg C flows into the pipe through a large inlet. It then mixes with a warmer fluid at 40 deg C that enters through a smaller inlet located at the elbow. The pipe dimensions are in inches, and the fluid properties and boundary conditions are given in SI units. Because the Reynolds number for the flow at the larger inlet is ``50,800``, a turbulent flow model is required.
#
# What PyWorkbench capabilities this use case covers:
#    - Initiating the Ansys Workbench server locally and establishing a connection with a local client.
#    - Uploading the required input data from client working directory to server working directory.
#    - Executing the Ansys Workbench journal (.wbjn) script on the server, which will execute the Fluent simulation using setup.jou and solve.jou TUI scripts. refer assets for simulation input data.
#    - Downloading the results from the server to client.
#    - Shutting down the server.

#%%
# Performed required imports
# Performing essential imports for Ansys Workbench, pathlib to handle filesystems path.

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/ansys-fluent-workflow.png"
# sphinx_gallery_end_ignore
import pathlib

from ansys.workbench.core import launch_workbench

#%%
# Use the current (this script) directory as working directory

workdir = pathlib.Path("__file__").parent
assets = workdir / "assets"
scripts = workdir / "scripts"

#%%
# Launch the workbench session with specified client working directories

wb = launch_workbench(client_workdir=str(workdir.absolute()), use_insecure_connection=True)

#%%
# Uploading the input data
# Upload several input files (Geometry, Ansys Fluent simulation setup and solve journal files ), which will be transferred to the host.

wb.upload_file(str(assets / "mixing_elbow.scdoc"))
wb.upload_file(str(scripts / "setup.jou"))
wb.upload_file(str(scripts / "solve.jou"))

#%%
# Executing a workbench script
# This will configure the workbench project schematic. This file is Ansys Workbench recorded journal file (Python Script). This can be easily configured as per requirement.
# >Note: For a better understanding of how meshing, setup, and solve workflows are being utilized, please refer to the project.wbjn file.

wb.run_script_file(str(scripts / "project.wbjn"))

#%%
# Downloading output files to the client-side working directory
# Here, only the contour saved during the simulation data post-processing is being downloaded. But one can download all the output as required.

wb.download_file("temperature_contour.jpeg")

#%%
# Shutdown the Ansys Workbench server session

wb.exit()
