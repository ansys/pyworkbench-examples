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
Cyclic symmetry analysis with PyWorkbench/PyMechanical
------------------------------------------------------

This example demonstrates using PyWorkbench to manage projects on a remote host, run scripts, and handle output files. It covers launching services, uploading files, executing scripts, and visualizing results using PyMechanical.
"""
# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/cyclic-symmetry-analysis.png"
# sphinx_gallery_end_ignore
import os
import pathlib

from ansys.mechanical.core import connect_to_mechanical
from ansys.workbench.core import launch_workbench

#%% Utility to display a local image file

def display_image(local_path):
    from matplotlib import image as mpimg
    from matplotlib import pyplot as plt

    image1 = mpimg.imread(local_path)
    plt.figure(figsize=(15, 15))
    plt.axis("off")
    plt.imshow(image1)
    plt.show()

#%%
# Launch the Workbench service on a remote host machine, specifying the remote host machine name and user login credentials.
# Define several directories that will be used during the session.
# `workdir` is set to the parent directory of the current file.
# `scripts` is a subdirectory within the working directory.
# The `launch_workbench` function is called to start a Workbench session with specified directory.

workdir = pathlib.Path("__file__").parent
scripts = workdir / "scripts"

wb = launch_workbench(client_workdir=str(workdir.absolute()), use_insecure_connection=True)

#%%
# Upload the project files to the server using the `upload_file_from_example_repo` method.
# The file to upload is `sector_model.cdb`.

wb.upload_file_from_example_repo("cyclic-symmetry-analysis/cdb/sector_model.cdb")

#%%
# Execute a Workbench script (`project.wbjn`) to define the project and load the geometry using the `run_script_file` method.
# The name of the system created is stored in `sys_name`.

sys_name = wb.run_script_file(str(scripts / "project.wbjn"))

#%%
# Start a PyMechanical server for the system using the `start_mechanical_server` method.
# Create a PyMechanical client session connected to this server using `connect_to_mechanical`.

server_port = wb.start_mechanical_server(system_name=sys_name)
mechanical = connect_to_mechanical(ip='localhost', port=server_port)

#%%
# Read and execute the script `cyclic_symmetry_analysis.py` via the PyMechanical client using `run_python_script_from_file`.
# This script typically contains commands to mesh and solve the model.
# The output of the script is printed.

mech_output = mechanical.run_python_script_from_file(str(scripts / "cyclic_symmetry_analysis.py"))
print(mech_output)

#%%
# Download the solver output file (`solve.out`) from the server to the PyWorkbench client's working directory and print its contents.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[5].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Download an image file (`deformation.png`) from the Mechanical server to the PyWorkbench client's working directory and display it using `display_image` utility defined above.

mechanical_solver_output = os.path.join(mechanical_solver_dir, "deformation.png")
if os.path.exists(mechanical_solver_output):
    mechanical.download(mechanical_solver_output, target_dir=str(workdir))
    # display_image(str(workdir / "deformation.png"))   # enable this line only for interactive run
    os.remove(str(workdir / "deformation.png"))

#%%
# If needed, all Mechanical solver files from the server can be downloaded to PyWorkbench client working directory
# using wildcard file name specification. However, downloading all files is not recommended.

mechanical.download(os.path.join(mechanical_solver_dir, "*.*"), target_dir=str(workdir))

#%%
# Finally, the `exit` method is called on both the PyMechanical and Workbench clients to gracefully shut down the services, ensuring that all resources are properly released.

mechanical.exit()
wb.exit()
