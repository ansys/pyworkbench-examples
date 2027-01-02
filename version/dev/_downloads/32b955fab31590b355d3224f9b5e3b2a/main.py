# Copyright (C) 2023 - 2027 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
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
Cooled turbine blade using PyWorkbench/PyMechanical
---------------------------------------------------

This example demonstrates using PyWorkbench client to upload project files, run scripts, and handle
output files. It also includes launching PyMechanical to solve models and visualize results.
"""
#%%
# First, import the necessary modules. We import `pathlib` for handling filesystem paths and `os` for interacting with the operating system.
# The `launch_workbench` function from `ansys.workbench.core` is imported to start a Workbench session, and `connect_to_mechanical` from `ansys.mechanical.core` to start a Mechanical session.

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/cooled-turbine-blade.png"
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
# Launch the Workbench service on the local machine, using some options.
# Define several directories that will be used during the session.
# `workdir` is set to the parent directory of the current file.
# `scripts` is a subdirectory within the working directory.
# The `launch_workbench` function is called to start a Workbench session with specified directory.

workdir = pathlib.Path("__file__").parent
scripts = workdir / "scripts"

wb = launch_workbench(show_gui=True,client_workdir=str(workdir.absolute()), use_insecure_connection=True)

#%%
# Upload the project files to the server using the `upload_file_from_example_repo` method.
# The file to upload is `cooled_turbine_blade.wbpz`.


wb.upload_file_from_example_repo("cooled-turbine-blade/wbpz/cooled_turbine_blade.wbpz")

#%%
# Execute a Workbench script (`project.wbjn`) to define the project and load the geometry using the `run_script_file` method.
# The name of the system created is stored in `sys_name`.

sys_name = wb.run_script_file(str(scripts / "project.wbjn"))

#%%
# Start a PyMechanical server for the system using the `start_mechanical_server` method.
# Create a PyMechanical client session connected to this server using `connect_to_mechanical`.
# The project directory is printed to verify the connection.

server_port = wb.start_mechanical_server(system_name=sys_name)
mechanical = connect_to_mechanical(ip='localhost', port=server_port)
print(mechanical.project_directory)

#%%
# Read and execute the script `cooled_turbine_blade.py` via the PyMechanical client using `run_python_script_from_file`.
# This script typically contains commands to mesh and solve the turbine blade model.

mech_output = mechanical.run_python_script_from_file(str(scripts / "cooled_turbine_blade.py"))

#%%
# Download the solver output file (`solve.out`) from the server to PyWorkbench client directory and print its contents.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[1].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Download Mechannical image file (`stress.png`) to PyWorkbench client's working directory and display it

mechanical_solver_output = os.path.join(mechanical_solver_dir, "stress.png")
if os.path.exists(mechanical_solver_output):
    mechanical.download(mechanical_solver_output, target_dir=str(workdir))
    # display_image(str(workdir / "stress.png"))    # disable it so to help github build
    os.remove(str(workdir / "stress.png"))

#%%
# Finally, the `exit` method is called on both the PyMechanical and Workbench clients to gracefully shut down the services, ensuring that all resources are properly released.

mechanical.exit()
wb.exit()
