Test cases in lambda:
'''
{
  "httpMethod": "POST",
  "path": "/files",
  "body": "{\"url\": [\"https://5225birdtags3-01.s3.amazonaws.com/originals/myna_1.jpg\"]}",
  "headers": {
    "Content-Type": "application/json"
  }
}
'''

make sure this jpg is in s3

test in postman
<img width="1280" alt="image" src="https://github.com/user-attachments/assets/7a8e8b53-7f92-4c95-a5cd-3dd1ffd5fb6e" />


<img width="862" alt="image" src="https://github.com/user-attachments/assets/414fa42b-c651-4533-8327-c19bddf9940b" />

original;thumbnail;tagged are all deleted;
all records in dynamodb are deleted

