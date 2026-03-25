# COM-304 – Radar Tutorial (macOS)

## 1. Clone the repository
Clone this repository to your local machine.

## 2. Flash the board with UniFlash

### Step 1 — Download and Install UniFlash
- Download **UniFlash** from [TI’s website](https://www.ti.com/tool/UNIFLASH).  
- Install it on your Mac.

### Step 2 — Set SOP jumpers to Flash Mode
- **SOP0 = ON**  
- **SOP1 = OFF**  
- **SOP2 = ON**

### Step 3 — Connect the board
Plug the **AWR1843BOOST** board into your Mac via USB. (the DCA1000EVM must stay unplugged)

### Step 4 — Open UniFlash
- Launch **UniFlash**  
- Select the device: **AWR1843**

### Step 5 — Select firmware files
- Load the provided **.metafile**  
- Select the correct **.bin** firmware image

### Step 6 — Configure COM port
In the **COM port** field, enter the **configuration port**:
```bash
/dev/tty.usbmodemR20910491
```
The port name may vary. To find the correct port, you can use the command:
```bash
ls /dev/tty.*
```
You should see two ports: one for the configuration (used for flashing) and one for data (used for streaming). The configuration port usually is the one with the smaller number.

### Step 7 — Flash the firmware
Click **Load Image** to start flashing.

### Step 8 — Switch back to Functional Mode
Once flashing is complete, set SOP jumpers to functional mode:
- **SOP0 = ON**  
- **SOP1 = OFF**  
- **SOP2 = OFF**

### Possible errors
If you encounter the error `[12/09/2025, 14:17:05] [ERROR] Cortex_R4_0: XXXX Received unexpected data!!!XXXX
[12/09/2025, 14:17:05] [ERROR] Cortex_R4_0: Not able to connect to serial port. Recheck COM port selected and/or permissions.`
Try:
- putting the  DCA1000EVM power switch to DC_JACK_5V_IN (only for the Flash process)
- disconnect the board 10 seconds and reconnect it
- press the reset button NRST (try in different ways)

## 3. Install virtual environment

### Step 1 - Install conda
If you don't have conda installed, download and install it from [Miniconda](https://docs.conda.io/en/latest/miniconda.html).

### Step 2 - Change directory
Change to the directory (using cd) `COM-304-Radar-tuto/project`

### Step 3 — Create conda environment
Create a new conda environment named `radar` using the command:
```bash
conda env create -f environment.yml
```

## 4. Test the installation

### Step 1 — Connect the board
Plug the **AWR1843BOOST** board and the **DCA1000EVM** into your Mac. And power on the DCA1000EVM.

### Step 2 - Activate the virtual environment
Activate the conda environment using the command:
```bash
conda activate radar
```

### Step 3 - Find the network interface
Find the network interface name using the command:
```bash
ifconfig
```
This command will show the current network interfaces. Look for the one that corresponds to the DCA1000EVM (usually `en10` or similar).

### Step 4 — Setup network interface
Setup the network interface using the command:
```bash
sudo ifconfig en10 inet 192.168.33.30 netmask 255.255.255.0 up
```
Replace `en10` with the correct interface name if it's different.

### Step 5 — Start the radar 
Start the radar streaming using the python script `project/src/streaming/start_radar_1.py`. 
You should see a red led on the AWR1843BOOST board indicating that the radar is streaming data.
You can use the command:
```bash
cd src
python -m streaming.start_radar_1
```

### Step 6 — Visualize the data
Start the visualization using the python script `project/src/streaming/stream_1r.py`. You should see the radar data in a matplotlib window.

## 5. Configure a second radar
To work with a dual radar setup, you need to configure a second radar with a different IP address. To do this, you can connect one **DCA1000EVM** board
via USB and run the following command to change its IP address:
```bash
python -m configuration.configure_radar_2 
```
Once the radar is configured, shut down the radar. Then switch the SW2.6 jumper on the **DCA1000EVM** from pin 11 (GND) to pin 6 (USER_SW1). This will tell the **DCA1000EVM** to use the new IP address
we configured with the `configure_radar_2.py` script. (and not the default one)

## 6. Test the dual radar setup

### Step 1 — Connect the board
To test the dual radar setup, connect the **AWR1843BOOST** board with the default IP address via USB and start the radar. (same steps as part 4)
Once the first radar is streaming, you can detach the two USB cables. (but keep the power and ethernet cables connected)

### Step 2 - Delete the first radar route

Delete the first radar route using the command:
```bash
sudo route delete -net 192.168.33.0/24
```

### Step 3 — Connect the second radar
Now connect the second **AWR1843BOOST** board (the one with the new IP address) via USB.

### Step 4 — Setup network interface for the second radar

Setup the network for the second radar using the command:
```bash
sudo ifconfig en12 inet 192.168.33.32 netmask 255.255.255.0 up
```
Replace `en12` with the correct interface name if it's different. (use `ifconfig` to find the correct name)

### Step 5 — Start the second radar
Start the second radar streaming using the python script `project/src/streaming/start_radar_2.py`.

### Step 6 — Visualize the dual radar data
Start the visualization using the python script `project/src/streaming/stream_2r.py`. You should see the radar data from both radars in two matplotlib windows.

## 7. Custom radar configuration
To create your own radar configuration, you can use the TI mmWave demo: https://dev.ti.com/gallery/view/mmwave/mmWave_Demo_Visualizer/ver/4.7.0/

You can then export a .cfg file and use it as a new radar configuration. (replace the file `project/configs/profile_super.cfg`)

## 8. More resources
- https://github.com/mmwave-capture-std/mmwave-capture-std/ (Python package to communicate with TI mmWave radars)
- https://www.ti.com (TI official page)
- https://www.ti.com/lit/ug/spruij4a/spruij4a.pdf?ts=1762426173102 (DCA1000EVM user guide)

## 9. License
The Clear BSD License

Copyright (c) 2023 Louie Lu <louielu@cs.unc.edu>
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted (subject to the limitations in the disclaimer
below) provided that the following conditions are met:

     * Redistributions of source code must retain the above copyright notice,
     this list of conditions and the following disclaimer.

     * Redistributions in binary form must reproduce the above copyright
     notice, this list of conditions and the following disclaimer in the
     documentation and/or other materials provided with the distribution.

     * Neither the name of the copyright holder nor the names of its
     contributors may be used to endorse or promote products derived from this
     software without specific prior written permission.

NO EXPRESS OR IMPLIED LICENSES TO ANY PARTY'S PATENT RIGHTS ARE GRANTED BY
THIS LICENSE. THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND
CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A
PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR
BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER
IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.

