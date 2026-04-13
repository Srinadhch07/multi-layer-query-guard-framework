#  Testing the chat API

    # curl -X POST http://localhost:8000/chat \
    #   -F "message=What do you see here?" \
    #   -F "image=@cat.jpg"

# Exptected output

# {
#   "reply": "That's a cute cat lying on the sofa!",
#   "type": "text",
#   "date": "2025-11-05",
#   "image_url": "/uploads/images/1f2e5cda-9b5e-4d9f-8a2c-bb50e0c8a37b.jpg"
# } 

# curl -X POST http://localhost:8000/chat \
#  -F "message=Hey, how are you?"


# Expected output

# {
#   "reply": "I'm doing great! How are you feeling today?",
#   "type": "text",
#   "date": "2025-11-05",
#   "image_url": null
# }