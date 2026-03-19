<!-- Initial prompt for AI to create the script --> 
Write a python script (I'm using Python 3.12.12 in home assistant) to get the current internet ip address.

Use three different services, though choose one randomly.

If the request fails, or the ip address is invalid, choose another until all providers are used, or a valid ip address is returned.

If no valid ip address is found, return the string "Failed to retrieve IP Address".

When a valid IP Address is found (the first one), compare the value to a file on disk in the current folder called previous_ip.txt. If the file doesn't exist, create it with the value "".

If the retrieved value is different from the value in the file, save the retrieved IP address to the file.

Return the reteived IP Address.

<!-- Second itteration -->
Add the --debug argument, which can be used to detail what step the script is at, and which provider it using. Include as much detail as possible.
By default, no arguments means don't use debug option.

<!-- Final itteration -->
Update the code to ensure it knows where the previous_ip.txt files is, for example, if the script is run from another directory, make sure the file used is in the same directory as the script.
