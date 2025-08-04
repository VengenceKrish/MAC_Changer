#!/bin/env python3

import subprocess
import argparse
import re

def get_interface():
    interfaces = []
    result = subprocess.run(['ifconfig'], capture_output=True, text=True)

    if result.returncode == 0:
        # Standard Regex
        matches = re.findall(r'^(\w+):', result.stdout, re.MULTILINE)
        for match in matches:
            interfaces.append(match)
    else:
        print("Error running ifconfig:", result.stderr)
    # In case it's needed in the future.
    return interfaces

def get_arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--interface", dest="interface", help="Interface to change it's MAC address.")
    parser.add_argument("-m", "--mac", dest="mac", help="New MAC address.")
    arguments = parser.parse_args()

    if arguments.interface not in get_interface():
        #Code to handle error
        parser.error("[-] Specified interface does not exist, please run ifconfig and check available interfaces")

    if len(arguments.mac) != 17:
        #Code to handle error
        parser.error("[-] Invalid MAC address. Please provide in format 00:00:00:00:00:00")
    return arguments

def change_mac (interface, mac):
    try:
        print('Changing MAC address for ' + interface + ' to ' + mac)
        subprocess.call(['ifconfig', interface, 'down'])
        subprocess.call(['ifconfig', interface, 'hw', 'ether', mac])
        subprocess.call(['ifconfig', interface, 'up'])
    except TypeError:
        print("Error: Missing interface or MAC address")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

def get_mac(interface):
    try:
        # Execute the command and get the byte string output
        ifconfig_result = subprocess.check_output(['ifconfig', interface])

        # Decode the byte string into a regular string
        decoded_result = ifconfig_result.decode('utf-8')
        mac_search_result = re.search(r'\w\w:\w\w:\w\w:\w\w:\w\w:\w\w', decoded_result)

        if mac_search_result:
            return mac_search_result.group(0)
        else:
            print(f'[-] Could not read MAC address for interface {interface}.')
            return None

    except (subprocess.CalledProcessError, FileNotFoundError):
        # This code runs if either a CalledProcessError or FileNotFoundError is raised
        print(f'[-] Error: Could not execute ifconfig on interface {interface}.')
        print('[-] Please check if the interface name is correct and if you have the necessary permissions.')
        return None

arguments = get_arguments()

current_mac = get_mac(arguments.interface)
print(f'Current MAC address = {str(current_mac)}')

change_mac(arguments.interface, arguments.mac)

current_mac = get_mac(arguments.interface)
if current_mac == arguments.mac:
    print(f"[+] MAC address changed successfully for interface {arguments.interface}")
else:
    print(f'[-] Unknown Error occurred. MAC address was not changed.')