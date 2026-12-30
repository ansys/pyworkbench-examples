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
PyWorkbench: PyMechanical-Granta MI STK Example (NASA Rotor67 Fan Blade Model - Inverse Solve)
----------------------------------------------------------------------------------------------

Mechanical Use Case: Inverse-Solving Analysis of a Rotor Fan Blade with Disk
"""
#%%
# This is a Ansys Mechanical use case to demonstrates PyWorkbench features and its connection with PyMechanical-Granta MI STK like:
#  - Launch the Workbench server locally and connect a local client to the server
#  - Connect to the Granta MI server using STK and download required material data to consume in the simulation setup.
#  - Update the required input data
#  - Run the wbjn script on the server which will run the Mechanical simulation using project.wbjn & python scripts.
#  - Download the results from the server
#  - Disconnect the client from the server and shutdown the server
#
# Description:
#    The NASA Rotor 67 fan bladed disk is a subsystem of a turbo fan compressor set used
#    in aerospace engine applications. This sector model, representing a challenging industrial
#    example for which the detailed geometry and flow information is available in the public
#    domain, consists of a disk and a fan blade with a sector angle of 16.364 degrees.
#    The sector model represents the running condition or hot geometry of the blade. It is
#    already optimized at the running condition under loading. The primary objective is to
#    obtain the cold geometry (for manufacturing) from the given hot geometry using inverse solving.

#%%
# Import necessary libraries

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/grantami-integration.png"
# sphinx_gallery_end_ignore
import os
import pathlib
import sys

from ansys.mechanical.core import launch_mechanical
from ansys.mechanical.core.examples import download_file
from ansys.workbench.core import launch_workbench
from matplotlib import image as mpimg
from matplotlib import pyplot as plt


#%% Utility to display a local image file                                                                          
def display_image(local_path):
    from matplotlib import image as mpimg
    from matplotlib import pyplot as plt
                                                                                                                       image1 = mpimg.imread(local_path)
    plt.figure(figsize=(15, 15))
    plt.axis("off")                                                                                                    plt.imshow(image1)
    plt.show()

#%%
# Specify working directory

workdir = pathlib.Path("__file__").parent
scripts = workdir / "scripts"
assets = workdir / "assets"

#%%
# Launch Workbench as a service; using some options

wb = launch_workbench(client_workdir=str(workdir.absolute()), use_insecure_connection=True)

#%%
# Install Granta Scriptting Toolkit
# Note: To install Granta Scriptting Toolkit (STK), download the `Granta MI Enterprise Product` from Ansys Customer Portal.
# Granta STK file = "granta_miscriptingtoolkit-3.2.164-py3-none-any.whl"
# Granta STK is part of licensed Granta MI Enterprise Product.
# Granta MI STK Workflow
# Define function to import material from Granta MI Server
#
# Connect to Granta MI Service Layer
#
# Write a material card specific to selected Solver
#
# In this case exporting the material data in Ansys Mechanical Specific format in .xml file, which will get read by Ansys Mechanical Solver using PyMechnical API's.
#
# Note: In order to access the Granta service layer instance deployed for ACE, you must have the necessary permissions. Additionally, this instance can only be accessed through a VPN in case of remote access. Ensure that your VPN is active before proceeding.

GRANTAMI_ENDPOINT = os.getenv('GRANTA_ENDPOINT', None)
if not GRANTAMI_ENDPOINT:
    raise ValueError("GRANTA_ENDPOINT environment variable not set")

#%%
# Use matlabplotlib to display the images.

def getMaterial(name,output):

    from GRANTA_MIScriptingToolkit import granta as mpy
    mi = mpy.connect(GRANTAMI_ENDPOINT, autologon=True)
    db = mi.get_db('MaterialUniverse')
    table = db.get_table('MaterialUniverse')

    # Search for material
    rec = table.search_for_records_by_name(name)[0]
    exporter = rec.get_available_exporters(package="Ansys Workbench")[0]
    # Check if any required parameters are needed for export!
    parameters_required = exporter.get_parameters_required_for_export([rec])
    if parameters_required != {}:
        print("Parameters required!   :    ", parameters_required)
        sys.exit()
    exporter.run_exporter([rec], parameter_defs=parameters_required)

    path_to_save = str(workdir.absolute())
    exporter.save(file_path=path_to_save, file_name=name)
    file_extension = exporter.default_file_extension
    print(f"Exporter output saved to \"{path_to_save}{name}.{file_extension}\"")

#%%
# Export the required material in xml file format from Granta MI to import it into Mechanical

imp_materials = ['Structural steel, ASTM A500 Grade A']
for nmat in imp_materials:
    # Get the material from Granta
    getMaterial(nmat,'gradeA')

#%%
# Upload input files from example data repo to the server working directory

wb.upload_file_from_example_repo("blade-geometry.pmdb","grantami-integration/pmdb")
wb.upload_file_from_example_repo("results.csv","grantami-integration/csv")
wb.upload_file_from_example_repo("temperature-data.txt","grantami-integration/txt")

#%%
# Upload input files from client working directory to server working directory

wb.upload_file("Structural steel, ASTM A500 Grade A.xml")

#%%
# Run a Workbench script to define the project workflow and reads material data exported from Granta MI

sys_name = wb.run_script_file(str((assets / "project.wbjn").absolute()))

#%%
# Start PyMechanical server on the system, then create a PyMechanical client session to solve Inverse analysis on NASA 67 Fan Blade Model

server_port = wb.start_mechanical_server(system_name=sys_name)
mechanical = launch_mechanical(start_instance=False, ip='localhost', port=server_port)

#%%
# Download required files from the PyMechanical embedding example data repo

#%%
# Download the geometry file
geometry_path = download_file("example_10_td_055_Rotor_Blade_Geom.pmdb", "pymechanical", "embedding")

#%%
# Download the CFX pressure data
cfx_data_path = download_file("example_10_CFX_ExportResults_FT_10P_EO2.csv", "pymechanical", "embedding")

#%%
# Download the temperature data
temp_data_path = download_file("example_10_Temperature_Data.txt", "pymechanical", "embedding")

#%%
# File path corrections

geometry_path = geometry_path.replace("\\",r"/")
cfx_data_path = cfx_data_path.replace("\\",r"/")
temp_data_path = temp_data_path.replace("\\",r"/")

#%%
# Pass this vairable info to the PyMechanical instance

mech_output = mechanical.run_python_script(f"""
geometry_path='{geometry_path}'
cfx_data_path='{cfx_data_path}'
temp_data_path='{temp_data_path}'
""")

#%%
# Run a Mechanical python script using PyMechanical to mesh and solve the model

mech_output = mechanical.run_python_script_from_file(str(scripts / "nasa_rotor_67_fan_blade_inverse_solve.py"))
print(mech_output)

#%%
# Download solver output files from PyMechanical server and print contents

mechanical_solver_dir = mechanical.run_python_script("ExtAPI.DataModel.AnalysisList[0].WorkingDir")
mechanical_solver_output = os.path.join(mechanical_solver_dir, "solve.out")
mechanical.download(mechanical_solver_output, target_dir=str(workdir))
with open(str(workdir / "solve.out"), "r") as f:
    print(f.read())
os.remove(str(workdir / "solve.out"))

#%%
# Download postprocess/output images from PyMechanical server and display

mechanical_solver_output = os.path.join(mechanical_solver_dir, "thermal_strain.png")
if os.path.exists(mechanical_solver_output):
    mechanical.download(mechanical_solver_output, target_dir=str(workdir))
    # display_image(str(workdir / "thermal_strain.png"))    # bypass so it won't fail on github build
    os.remove(str(workdir / "thermal_strain.png"))

#%%
# shut down PyMechanical and PyWorkbench sessions

mechanical.exit()
wb.exit()
