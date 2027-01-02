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
Basic operations of PyWorkbench
-------------------------------

This example showcases PyWorkbench capabilities such as logging, file uploading/downloading.
"""
#%%
# First, import the necessary modules. We import `pathlib` for handling filesystem paths and
# `os` for interacting with the operating system. The `launch_workbench` function from
# `ansys.workbench.core` is imported to start a Workbench session.

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/basic-operations.png"
# sphinx_gallery_end_ignore
import os
import pathlib

from ansys.workbench.core import launch_workbench

#%%
# Usually PyWorkbench server can be launched without specifying a working directory, especially
# when the server is launched on a remote machine on which directory structure is unknown.
# To demonstrate file transfer between PyWorkbench server and client, here in this example, we
# specify working directory for both server and client. Note that these two directories should
# NEVER be the same.
# Here, we define several directories that will be used during the session.
# `example_dir` is set to the directory containing the current file.
# `server_workdir`, `client_workdir`, and `alternative_target_dir` are subdirectories within the working directory.

example_dir = pathlib.Path("__file__").parent
server_workdir = example_dir / "server_workdir"
client_workdir = example_dir / "client_workdir"
alternative_target_dir = example_dir / "alternative_target_dir"

#%%
# The `launch_workbench` function is called to start a Workbench session.
# Arguments `server_workdir` and `client_workdir` are set to absolute paths.

wb = launch_workbench(
    server_workdir=str(server_workdir.absolute()),
    client_workdir=str(client_workdir.absolute()),
    use_insecure_connection=True
)

#%%
# This command demonstrates how to download files from the server using a wildcard.
# The `download_file` method is used to fetch all files matching the pattern `server1.*` from the server to the client.
# If there are multiple source files, the downloaded will be a zip of the files.

downloaded_file_name1 = wb.download_file('server1.*')

#%%
# This command downloads the entire contents of the server directory to an alternative local directory specified by `alternative_target_dir`.

downloaded_file_name2 = wb.download_file('*', target_dir=alternative_target_dir)

#%%
# This command shows how to upload files to the server using wildcards.
# All `.txt` files and files matching the pattern `model?.prt` in the client directory are uploaded to the server.

wb.upload_file('*.txt', 'model?.prt')

#%%
# Here, files are uploaded from an alternative directory, and non-existing files are specified.
# The `show_progress` parameter is set to `False` to disable the progress bar during the upload.

wb.upload_file(os.path.join(alternative_target_dir, 'app.py'), 'non_existing_file1', 'non_existing_file2', show_progress=False)

#%%
# This segment sets up a log file for the script execution.
# The `set_log_file` method directs the logs to a file on client side, and `run_script_file` executes a script with `info` log level.
# The server log when running the script is written to the log file.

log_file_name = 'wblog.txt'
wb.set_log_file(log_file_name)
wb.run_script_file('wb.wbjn', log_level='info')

#%%
# To change the logging configuration, we first disable the log file using `reset_log_file`.
# With that, the server log is now written to the console instead of a log file.
# The log level is again set to `info` using `set_console_log_level`.
# The script is run again and the server log should now be printed on the console.

wb.reset_log_file()
wb.set_console_log_level('info')
wb.run_script_file('wb.wbjn', log_level='info')

#%%
# Now we set the console log level to `error` instead of `info`, which makes the logging more restrictive.
# The script is executed again. Although the server script is run with `info` level logging, only those
# log messages with `error` level or above are shown on the console.

wb.set_console_log_level('error')
wb.run_script_file('wb.wbjn', log_level='info')

#%%
# Finally, we exit PyWorkbench client session. The server will be shut down given that it was started
# by the client.

wb.exit()
