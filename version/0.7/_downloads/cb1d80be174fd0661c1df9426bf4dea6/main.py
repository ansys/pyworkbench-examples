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
Solve both 2D general axisymmetric rotor and 3D rotor models
------------------------------------------------------------

This example demonstrates running PyWorkbench service to solve rotor models using PyMechanical.
It includes steps for uploading files, executing scripts, downloading results, and displaying output images.
"""
# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/axisymmetric-rotor.png"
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
# Launch the Workbench service on the local machine using specific options.
# Define the working directory and subdirectory for scripts.
# The `launch_workbench` function starts a Workbench session with the specified directory.

workdir = pathlib.Path("__file__").parent
scripts = workdir / "scripts"

wb = launch_workbench(client_workdir=str(workdir.absolute()), use_insecure_connection=True)

#%%
# Upload the project files to the server using the `upload_file_from_example_repo` method.
# The files uploaded are `axisymmetric_model.agdb`, `rotor_3d_model.agdb`.

wb.upload_file_from_example_repo("axisymmetric-rotor/agdb/axisymmetric_model.agdb")
wb.upload_file_from_example_repo("axisymmetric-rotor/agdb/rotor_3d_model.agdb")

#%%
# Execute a Workbench script (`project.wbjn`) to define the project and load the geometry.
# The names of the newly created Mechanical systems are returned.

sys_names = wb.run_script_file(str(scripts / "project.wbjn"))
three_d_solid_system = sys_names[0]
axi_symm_system = sys_names[1]

#%%
# Start a PyMechanical server for the Axi-symm system and create a PyMechanical client session to solve the 2D general axisymmetric rotor model.

server_port = wb.start_mechanical_server(system_name=axi_symm_system)
mechanical = connect_to_mechanical(ip='localhost', port=server_port)

#%%
# Execute the script `axisymmetric_rotor.py` via the PyMechanical client to mesh and solve the 2D general axisymmetric rotor model.
# The output of the script is printed.

mech_output = mechanical.run_python_script_from_file(str(scripts / "axisymmetric_rotor.py"))
print(mech_output)

#%%
# Download the Mechanical solver output file for the Modal Campbell Analysis and print its content.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[2].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Download solver image file (`tot_deform_2D.png`) and display it using `matplotlib`.

mechanical_solver_output = os.path.join(mechanical_solver_dir, "tot_deform_2D.png")
if os.path.exists(mechanical_solver_output):
    mechanical.download(mechanical_solver_output, target_dir=str(workdir))
    # display_image(str(workdir / "tot_deform_2D.png"))    # bypass so it won't fail on github build
    os.remove(str(workdir / "tot_deform_2D.png"))

#%%
# Download the Mechanical solver output file for the Unbalance Response Analysis and print its content.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[3].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Shutdown the Mechanical server; Save, archive and download the Workbench project.

mechanical.exit()
# wb.download_project_archive("test_name", show_progress=True)    # comment it out for performance

#%%
# Start a PyMechanical server for the 3D rotor model system and create a PyMechanical client session.
# The project directory is printed to verify the connection.

server_port = wb.start_mechanical_server(system_name=three_d_solid_system)
mechanical = connect_to_mechanical(ip='localhost', port=server_port)

#%%
# Read and execute the script `rotor_3d.py` via the PyMechanical client to mesh and solve the 3D rotor model.
# The output of the script is printed.

mech_output = mechanical.run_python_script_from_file(str(scripts / "rotor_3d.py"))
print(mech_output)

#%%
# Download the Mechanical solver output file for the Modal Campbell Analysis and print its content.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[2].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Download solver image file (`tot_deform_3D.png`) and display it using `matplotlib`.

mechanical_solver_output = os.path.join(mechanical_solver_dir, "tot_deform_3D.png")
if os.path.exists(mechanical_solver_output):
    mechanical.download(mechanical_solver_output, target_dir=str(workdir))
    # display_image(str(workdir / "tot_deform_3D.png"))    # bypass so it won't fail on github build
    os.remove(str(workdir / "tot_deform_3D.png"))

#%%
# Download the Mechanical solver output file for the Unbalance Response Analysis and print its content.

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[3].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Shutdown the Mechanical server

mechanical.exit()

#%%
# Save, archive and download the Workbench project including all Mechanical files

# wb.download_project_archive("test_name", show_progress=True)    # comment it out for performance

#%%
# Finally, call the `exit` method on PyWorkbench to gracefully shut down the service.

wb.exit()
