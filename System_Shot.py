# Please install fpdf via "pip install fpdf2" before running
import psutil
import platform
from datetime import datetime
# Also install setuptools for use with GPUtil for GPU stats
import setuptools
import GPUtil
import fpdf
import random

# Convert bytes to KB/MB/GB/TB/PB
def get_bytes(bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

# Define variables, obtain basic system info
specification = platform.uname()
System = "OS: " + str(specification.system) + " " + str(specification.release)
Version = "version " + str(specification.version)
Name = "PC Name: " + str(specification.node)
Machine = "Architecture: " + str(specification.machine)
Processor = "Processor: " + str(specification.processor)

# Obtain Boot Time Statistics for the PC
boot_time_timestamp = psutil.boot_time()
boot = datetime.fromtimestamp(boot_time_timestamp)
Date = str(boot.day) + "/" + str(boot.month) + "/" + str(boot.year)
Time = str(boot.hour) + ":" + str(boot.minute) + ":" + str(boot.second)
Boot_Time = "Boot Time: " + Date + " " + Time

# number of CPU cores
Physc_Cores = ("Physical cores: " + str(psutil.cpu_count(logical=False)))
Total_Cores = ("Total cores: " + str(psutil.cpu_count(logical=True)))
# CPU frequencies
cpufreq = psutil.cpu_freq()
Maxx_Freq = (f"Max Frequency: {cpufreq.max:.2f}Mhz")
Minn_Freq = (f"Min Frequency: {cpufreq.min:.2f}Mhz")
Curr_Freq = (f"Current Frequency: {cpufreq.current:.2f}Mhz")

# get the system memory details
svmem = psutil.virtual_memory()
Total_Mem_Sys = (f"Total: {get_bytes(svmem.total)}")
Avail_Mem_Sys = (f"Available: {get_bytes(svmem.available)}")
Used_Mem_Sys = (f"Used: {get_bytes(svmem.used)}")
Perc_Mem_Sys = (f"Percentage: {svmem.percent}%")

# get the swap memory details
swap = psutil.swap_memory()
Total_Mem_Swap = (f"Total: {get_bytes(swap.total)}")
Avail_Mem_Swap = (f"Free: {get_bytes(swap.free)}")
Used_Mem_Swap = (f"Used: {get_bytes(swap.used)}")
Perc_Mem_Swap = (f"Percentage: {swap.percent}%")

# get IO statistics since boot for Disk stats
disk_io = psutil.disk_io_counters()
Total_Read = (f"Total read: {get_bytes(disk_io.read_bytes)}")
Total_Write = (f"Total write: {get_bytes(disk_io.write_bytes)}")

# get IO statistics since boot for Network stats
net_io = psutil.net_io_counters()
Total_Bytes_Sent = (f"Total Bytes Sent: {get_bytes(net_io.bytes_sent)}")
Total_Bytes_Received = (f"Total Bytes Received: {get_bytes(net_io.bytes_recv)}")

# Get cross-platform GPU information
gpus = GPUtil.getGPUs()

# Begin creation of PDF file, be sure to use updated fpdf2 install
from fpdf import FPDF

# Instantiate the FPDF class (Portrait, inches, A4 format by default)
pdf = FPDF(unit="in", format="Letter")

# Add a single page to begin generating the report
pdf.add_page()

# Set the font: Times New Roman, bold style, size 16
pdf.set_font("Times", "B", 16)

# Add a cell with text width=8 inches, height=0.5 inches, text string, ln=True (move to next line)
pdf.cell(8, 0.5, "System Shot Results", ln=True, align='C')

# Set a different font for the body text
pdf.set_font("Times", "", 12)

# Begin by including System Information in the PDF file body
Title_A = ("=" * 25 + "System Information" + "=" * 25)
pdf.cell(0, 0.3, Title_A, ln=True)
pdf.cell(0, 0.3, Name, ln=True)
pdf.cell(0, 0.3, System + ", " + Version, ln=True)
pdf.cell(0, 0.3, Machine, ln=True)
pdf.cell(0, 0.3, Processor, ln=True)
pdf.cell(0, 0.3, Boot_Time, ln=True)

# Include CPU Info after system information is listed
Title_B = ("=" * 25 + "CPU Information" + "=" * 25)
pdf.cell(0, 0.3, Title_B, ln=True)
pdf.cell(0, 0.3, Physc_Cores, ln=True)
pdf.cell(0, 0.3, Total_Cores, ln=True)
pdf.cell(0, 0.3, Maxx_Freq, ln=True)
pdf.cell(0, 0.3, Minn_Freq, ln=True)
pdf.cell(0, 0.3, Curr_Freq, ln=True)
pdf.cell(0, 0.3, Physc_Cores, ln=True)

# Include additional CPU core usage statistics
pdf.cell(0, 0.3, "CPU Usage Per Core:", ln=True)
for i, percentage in enumerate(psutil.cpu_percent(percpu=True, interval=1)):
    Core = (f"Core {i}: {percentage}%")
    pdf.cell(0, 0.3, Core, ln=True)
Total_Core_Usage = (f"Total CPU Usage: {psutil.cpu_percent()}%")
pdf.cell(0, 0.3, Total_Core_Usage, ln=True)

# Include installed Memory Information (RAM) after CPU
Title_C = ("=" * 25 + "Memory Information" + "=" * 25)
pdf.cell(0, 0.3, Title_C, ln=True)
pdf.cell(0, 0.3, Total_Mem_Sys, ln=True)
pdf.cell(0, 0.3, Avail_Mem_Sys, ln=True)
pdf.cell(0, 0.3, Used_Mem_Sys, ln=True)
pdf.cell(0, 0.3, Perc_Mem_Sys, ln=True)

# Include additional SWAP memory information   
Title_D = ("=" * 10 + "SWAP" + "=" * 10)
pdf.cell(0, 0.3, Title_D, ln=True)
pdf.cell(0, 0.3, Total_Mem_Swap, ln=True)
pdf.cell(0, 0.3, Avail_Mem_Swap, ln=True)
pdf.cell(0, 0.3, Used_Mem_Swap, ln=True)
pdf.cell(0, 0.3, Perc_Mem_Swap, ln=True)

# List all available Disk (HDD/SDD) Information below
Title_E = ("=" * 25 + "Disk Information" + "=" * 25)
pdf.cell(0, 0.3, Title_E, ln=True)
pdf.cell(0, 0.3, "Partitions and Usage:", ln=True)
# get all disk partitions by iteration
partitions = psutil.disk_partitions()
for partition in partitions:
    Device = (f"=== Device: {partition.device} ===")
    pdf.cell(0, 0.3, Device, ln=True)
    Mount_Point = (f"  Mountpoint: {partition.mountpoint}")
    pdf.cell(0, 0.3, Mount_Point, ln=True)
    File_Sys_Type = (f"  File system type: {partition.fstype}")
    pdf.cell(0, 0.3, File_Sys_Type, ln=True)
    try:
        partition_usage = psutil.disk_usage(partition.mountpoint)
    except PermissionError:
        # this can be catched if the disk partition isn't ready
        continue
    Total_Size = (f"  Total Size: {get_bytes(partition_usage.total)}")
    pdf.cell(0, 0.3, Total_Size, ln=True)
    Total_Used = (f"  Used: {get_bytes(partition_usage.used)}")
    pdf.cell(0, 0.3, Total_Used, ln=True)
    Free = (f"  Free: {get_bytes(partition_usage.free)}")
    pdf.cell(0, 0.3, Free, ln=True)
    Percent = (f"  Percentage: {partition_usage.percent}%")
    pdf.cell(0, 0.3, Percent, ln=True)
pdf.cell(0, 0.3, Total_Read, ln=True)
pdf.cell(0, 0.3, Total_Write, ln=True)

# After finishing disk information, list Network Information
Title_F = ("=" * 25 + "Network Information" + "=" * 25)
pdf.cell(0, 0.3, Title_F, ln=True)
# get all network interfaces by iteration
if_addrs = psutil.net_if_addrs()
for interface_name, interface_addresses in if_addrs.items():
    for address in interface_addresses:
        Interface = (f"=== Interface: {interface_name} ===")
        pdf.cell(0, 0.3, Interface, ln=True)
        if str(address.family) == 'AddressFamily.AF_INET':
            IP_Address = (f"  IP Address: {address.address}")
            pdf.cell(0, 0.3, IP_Address, ln=True)
            Netmask_A = (f"  Netmask: {address.netmask}")
            pdf.cell(0, 0.3, Netmask_A, ln=True)
            Broadcast_IP = (f"  Broadcast IP: {address.broadcast}")
            pdf.cell(0, 0.3, Broadcast_IP, ln=True)
        elif str(address.family) == 'AddressFamily.AF_PACKET':
            MAC_Address = (f"  MAC Address: {address.address}")
            pdf.cell(0, 0.3, MAC_Address, ln=True)
            Netmask_B = (f"  Netmask: {address.netmask}")
            pdf.cell(0, 0.3, Netmask_B, ln=True)
            Broadcast_MAC = (f"  Broadcast MAC: {address.broadcast}")
            pdf.cell(0, 0.3, Broadcast_MAC, ln=True)
pdf.cell(0, 0.3, Total_Bytes_Sent, ln=True)
pdf.cell(0, 0.3, Total_Bytes_Received, ln=True)

# Include additional GPU information if available
Title_G = ("=" * 25 + "GPU Information" + "=" * 25)
pdf.cell(0, 0.3, Title_G, ln=True)
if not gpus:
    pdf.cell(0, 0.3, "No GPU detected.", ln=True)
else:
    for gpu in gpus:
        GPU_Name = (f"GPU: {gpu.name}")
        pdf.cell(0, 0.3, GPU_Name, ln=True)
        Total_VRAM = (f"Total VRAM: {gpu.memoryTotal} MB")
        pdf.cell(0, 0.3, Total_VRAM, ln=True)
        Used_VRAM = (f"Used VRAM: {gpu.memoryUsed} MB")
        pdf.cell(0, 0.3, Used_VRAM, ln=True)
        Free_VRAM = (f"Free VRAM: {gpu.memoryFree} MB")
        pdf.cell(0, 0.3, Free_VRAM, ln=True)

# Generate a unique six-digit code for use with PDF file title
Code = f"{random.randint(0, 999999):06d}"  # Alway use 6 digits

# Save to a PDF file, print "Done!" to signify completion
pdf.output("System_Shot-" + Code + ".pdf")
print("Done!")