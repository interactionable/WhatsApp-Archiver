This script takes a WhatsApp chat export (with attachments) and turns it into a readable archive of the conversation, with all links and media embedded, as well as collated and presented at the end of the chat. This script worked on a chat export from my WhatsApp app on an iPhone 11. 

# To use
1. Export the WhatsApp chat (and make sure to include attachments) and save it on your desktop computer.
2. The export will be in the form of a zip file (e.g., "WhatsApp Chat - Friends chat.zip"). Unzip the file.
3. Verify that there's a file in the unzipped folder called _chat.txt file (containing all the conversations from the chat) and all the media from the conversation.
4. Copy the whatsapp_to_html.py Python script to the folder.
5. Run the script using the name of the .txt file as a parameter, e.g.: python3 whatsapp_to_html.py  _chat.txt

You should now have an HTML file called _chat.html that reproduces the conversation from the original chat. 
