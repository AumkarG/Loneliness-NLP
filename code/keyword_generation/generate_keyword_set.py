
import nltk

nltk.download('punkt')
nltk.download('stopwords')
from nltk import ngrams
from nltk.corpus import stopwords


emotion_list = ["sad","hurt","rejected","empty","lonely","alone","abandoned","horrible",
                "terrible","inadequate","sorrow","saddness","rejection",
                "emptiness","heartache","helpless","helplessness","grief","guilt","loss","lost","unhappy","unhappiness"]



emotion_verbs = ["feel","feeling","felt","feels"]


need_verbs = ["need","needed","needs","needing","want","wanting","wants","wanted","desired","desires","desired","desiring","seeking","seeks","seeked","seek","no","not","cannot have","can't have","cant have","couldn't have","could not have","don't have","do not have","dont have","doesn't have","does not have","missing","miss","missed","misses","lacking","lack","lacks","lacked","lack of","without","wish","wished","wishes","wishing","look","looking","search","searched","searches","searching" ]

need_items = ["boyfriend","girlfriend","wife","husband","partner","romance","friend","friends","friendship","company","companionship","love","guidance","support"]

simple_keywords = ["lonely","alone","loneliness","loner","lonesome","lonelier","loneliest","isolated","isolaton"]



bigram_list = []
for emotion in emotion_list:
    for verb in emotion_verbs:
        combine = f"{verb} {emotion}"
        bigram_list.append(combine)

for need in need_verbs:
    for item in need_items:
        combine = f"{need} {item}"
        bigram_list.append(combine)

for keyword in simple_keywords:
    bigram_list.append(keyword)

print(f"Total phrases: {len(bigram_list)}")
with open("keyword_generation/outputs/keyword_phrases.txt","w") as f:
    for bigram in bigram_list:
        f.write(f"{bigram}\n")  

print(bigram_list)
        
