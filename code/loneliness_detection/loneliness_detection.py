
import json
import time
import csv
import pandas as pd

input_filename = "/home/agadekar8/loneliness_taxonomy/data/2019_01.json"
output_filename = "/home/agadekar8/loneliness_taxonomy/outputs/refined_keywrds_ngram.json"
output_filename_excel = "/home/agadekar8/loneliness_taxonomy/outputs/refined_keywrds_ngram.xlsx"
keys_to_keep = ["subreddit", "subreddit_id", "author", "selftext", "url","title"]

#keywords = ["lone", "alone", "loner", "lonely", "lonesome", "lonelier", "loneliest", "loneliness", "isolated", "depressed", "lost", "sad", "feeling", "angry", "feel", "felt", "leave", "afraid", "fear", "left", "needed", "seclusion", "solitude", "silence", "quiet", "sleepless", "meditate", "peace", "desire", "self", "remain", "closeness", "oneself", "desert", "escape", "feelings", "thoughts", "pray", "community", "exclusive", "exclusivity", "unease", "companion", "privacy", "corner", "horrible", "self-hatred", "boredom", "emptiness", "alienation", "vulnerability", "longing", "anxiety", "frustration", "terrible", "pain", "homesickness", "disappointment", "heartbreak", "sorrow", "sadness", "rejection", "hurts", "helpless", "darkness", "introspection", "crave", "isolation", "wilderness", "reflection", "enjoying", "seeking", "relative", "mental", "stillness", "remote", "island", "contemplation", "grief", "spiritual", "alleviate", "despair", "guilt", "confusion", "stress", "loss", "unhappiness", "abandonment", "social", "combat", "distance"]
#keywords = ["lone", "alone", "loner", "lonely", "lonesome", "lonelier", "loneliest", "loneliness", "isolated", "depressed",  "sad", "angry","afraid", "fear", "seclusion", "solitude", "sleepless",  "closeness", "oneself",  "pray",  "unease", "self-hatred", "boredom", "emptiness", "alienation", "vulnerability", "longing", "anxiety", "frustration",  "pain", "homesickness", "disappointment", "heartbreak", "sorrow", "sadness", "rejection", "hurts", "helpless",  "crave", "isolation", "wilderness", "mental", "stillness",  "contemplation", "grief",  "alleviate", "despair", "guilt", "stress","unhappiness", "abandonment"]
#keywords = ["secluded","seclusion"]
#keywords = ["feeling secluded","feel secluded","felt secluded","feels secluded","feeling seclusion","feel seclusion","felt seclusion","feels seclusion","feels so secluded","feeling so secluded","feel so secluded","felt so secluded"]

#keywords = ["feel terrible","feeling terrible","feels terrible","felt terrible","feel so terrible","feeling so terrible","feels so terrible","felt so terrible"]
#keywords = ["seeking friendship","seeking company","seeking someone"]
#, "withdrawal", "friendship", "detachment", "remoteness", "estrangement", "homesick", "lonesomeness", "solitariness", "unhappily", "friendless", "isolating", "solitudinous"]

#aseem_list


keywords = ["lonely","loneliness", "isolation","isolated",
    "separation","feeling rejected", "not being part","feel rejected","feel rejection"
    "no understanding","feeling different","felt different","feel different"
    "trapped inside", "cannot trust",
    "lack of closeness",  "lack of respect",  "lack of support",  "abandonment",
    "lack of guidance","unfulfilled social desire","anger",
    "emptiness","empty inside","feeling lost", "hopelessness","negativity",   "powerlessness",
    "restlessness", "unhappiness",  "depression",
    "frustration",
    "absence", "fear of intimacy",
    "insecurity", "shyness","low self esteem","relationship with self",
    "expectations", "negativity",
    "laziness", "drinking",
    "aggression", "mental illbeing","high independence","low independence","sensitivity",
    "introversion","holding back","being too open",
    "parent absent","maladaptive family background","aversive social experience","social rejection",
    "betrayal","lack of attachment",
    "lack of reassurance","lack of opportunity for nurturance",
    "lack of specific relationship",
    "no partner",
    "no friend", "no group", "no soulmate", "no attachment figure", "lack of sharing", "cannot share",
     "lack of commitment", "relational issue", 
    "relational distancing", "social isolation structural", "physical isolation", "bereavement", "internal imbalance",
    "social marginality",
    "being alone with issue", "non relational issue", "aimlessness",
     "express loneliness",  "reflection",
    "remember others",
    "silence", "communicate", "open up", "self acceptance", "self care", "self esteem", "inner balance",
    "independence","change life", "being proactive", "understand self", "good relationship with self", 
    "inspiration by others", "faith", "prayer", "professional help", "therapy", 
    "commit to aim", "nature", "movement", "daily responsibilities", "social interaction", 
    "interaction with close others",
    "non human company",
    "responsive interactions", "compensate with other relationship", "revive relationships", "start new relationship", "new partnership", "expand network",
  ]


keywords = ['feel sad', 'feeling sad', 'felt sad', 'feels sad', 'feel hurt', 'feeling hurt', 'felt hurt', 'feels hurt', 'feel rejected', 'feeling rejected', 'felt rejected', 'feels rejected', 'feel empty', 'feeling empty', 'felt empty', 'feels empty', 'feel lonely', 'feeling lonely', 'felt lonely', 'feels lonely', 'feel alone', 'feeling alone', 'felt alone', 
'feels alone', 'feel abandoned', 'feeling abandoned', 'felt abandoned', 'feels abandoned', 'feel horrible', 'feeling horrible', 'felt horrible', 'feels horrible', 'feel terrible', 'feeling terrible', 'felt terrible', 'feels terrible', 'feel inadequate', 'feeling inadequate', 'felt inadequate', 'feels inadequate', 'feel sorrow', 'feeling sorrow',
 'felt sorrow', 'feels sorrow', 'feel saddness', 'feeling saddness', 'felt saddness', 'feels saddness', 'feel rejection', 'feeling rejection', 'felt rejection', 'feels rejection', 'feel emptiness', 'feeling emptiness', 'felt emptiness', 'feels emptiness', 'feel heartache', 'feeling heartache', 'felt heartache', 'feels heartache', 'feel helpless', 'feeling helpless', 'felt helpless', 'feels helpless', 'feel helplessness', 'feeling helplessness', 'felt helplessness', 'feels helplessness', 
 'feel grief', 'feeling grief', 'felt grief', 'feels grief', 'feel guilt', 'feeling guilt', 'felt guilt', 'feels guilt', 'feel loss', 'feeling loss', 'felt loss', 'feels loss', 'feel lost', 'feeling lost', 'felt lost', 'feels lost', 'feel unhappy', 'feeling unhappy', 'felt unhappy', 'feels unhappy', 'feel unhappiness', 'feeling unhappiness', 'felt unhappiness', 'feels unhappiness', 'need boyfriend', 'need girlfriend', 'need wife', 'need husband', 'need partner', 'need romance', 'need friend', 'need friends', 'need friendship', 'need company', 'need companionship', 'need love', 'need guidance', 'need support', 'needed boyfriend',
  'needed girlfriend', 'needed wife', 'needed husband', 'needed partner', 'needed romance', 'needed friend', 'needed friends', 'needed friendship', 'needed company', 'needed companionship', 'needed love', 'needed guidance', 'needed support', 'needs boyfriend', 'needs girlfriend', 'needs wife', 'needs husband', 'needs partner', 'needs romance', 'needs friend', 'needs friends', 'needs friendship', 'needs company', 'needs companionship', 'needs love', 'needs guidance', 'needs support', 'needing boyfriend', 'needing girlfriend', 'needing wife', 'needing husband', 'needing partner', 'needing romance', 'needing friend', 'needing friends', 
  'needing friendship', 'needing company', 'needing companionship', 'needing love', 'needing guidance', 'needing support', 'want boyfriend', 'want girlfriend', 'want wife', 'want husband', 'want partner', 'want romance', 'want friend', 'want friends', 'want friendship', 'want company', 'want companionship', 'want love', 'want guidance', 'want support', 'wanting boyfriend', 'wanting girlfriend', 'wanting wife', 'wanting husband', 'wanting partner', 'wanting romance', 'wanting friend', 'wanting friends', 'wanting friendship', 'wanting company', 'wanting companionship', 'wanting love', 'wanting guidance', 'wanting support', 'wants boyfriend', 'wants girlfriend', 'wants wife', 'wants husband', 'wants partner', 'wants romance', 'wants friend', 'wants friends', 'wants friendship', 'wants company', 'wants companionship', 'wants love', 'wants guidance', 'wants support', 'wanted boyfriend', 'wanted girlfriend', 'wanted wife', 'wanted husband', 'wanted partner', 'wanted romance', 'wanted friend', 'wanted friends', 'wanted friendship', 'wanted company', 'wanted companionship', 'wanted love', 'wanted guidance', 'wanted support', 'desired boyfriend', 'desired girlfriend', 'desired wife', 'desired husband', 'desired partner', 'desired romance', 'desired friend', 'desired friends', 'desired friendship', 'desired company', 'desired companionship', 'desired love', 'desired guidance', 'desired support', 'desires boyfriend', 'desires girlfriend', 'desires wife', 'desires husband', 'desires partner', 'desires romance', 'desires friend', 'desires friends', 'desires friendship', 'desires company', 'desires companionship', 'desires love', 'desires guidance', 'desires support', 'desired boyfriend', 'desired girlfriend', 'desired wife', 'desired husband', 'desired partner', 'desired romance', 'desired friend', 'desired friends', 'desired friendship', 'desired company', 'desired companionship', 'desired love', 'desired guidance', 'desired support', 'desiring boyfriend', 'desiring girlfriend', 'desiring wife', 'desiring husband', 'desiring partner', 'desiring romance', 'desiring friend', 'desiring friends', 'desiring friendship', 'desiring company', 'desiring companionship', 'desiring love', 'desiring guidance', 'desiring support', 'seeking boyfriend', 'seeking girlfriend', 'seeking wife', 'seeking husband', 'seeking partner', 'seeking romance', 'seeking friend', 'seeking friends', 'seeking friendship', 'seeking company', 'seeking companionship', 'seeking love', 'seeking guidance', 'seeking support', 'seeks boyfriend', 'seeks girlfriend', 'seeks wife', 'seeks husband', 'seeks partner', 'seeks romance', 'seeks friend', 'seeks friends', 'seeks friendship', 'seeks company', 'seeks companionship', 'seeks love', 'seeks guidance', 'seeks support', 'seeked boyfriend', 'seeked girlfriend', 'seeked wife', 'seeked husband', 'seeked partner', 'seeked romance', 'seeked friend', 'seeked friends', 'seeked friendship', 'seeked company', 'seeked companionship', 'seeked love', 'seeked guidance', 'seeked support', 'seek boyfriend', 'seek girlfriend', 'seek wife', 'seek husband', 'seek partner', 'seek romance', 'seek friend', 'seek friends', 'seek friendship', 'seek company', 'seek companionship', 'seek love', 'seek guidance', 'seek support', 'no boyfriend', 'no girlfriend', 'no wife', 'no husband', 'no partner', 'no romance', 'no friend', 'no friends', 'no friendship', 'no company', 'no companionship', 'no love', 'no guidance', 'no support', 'not boyfriend', 'not girlfriend', 'not wife', 'not husband', 'not partner', 'not romance', 'not friend', 'not friends', 'not friendship', 'not company', 'not companionship', 'not love', 'not guidance', 'not support', 'cannot have boyfriend', 'cannot have girlfriend', 'cannot have wife', 'cannot have husband', 'cannot have partner', 'cannot have romance', 'cannot have friend', 'cannot have friends', 'cannot have friendship', 'cannot have company', 'cannot have companionship', 'cannot have love', 'cannot have guidance', 'cannot have support', "can't have boyfriend", "can't have girlfriend", "can't have wife", "can't have husband", "can't have partner", "can't have romance", "can't have friend", "can't have friends", "can't have friendship", "can't have company", "can't have companionship", "can't have love", "can't have guidance", "can't have support", 'cant have boyfriend', 'cant have girlfriend', 'cant have wife', 'cant have husband', 'cant have partner', 'cant have romance', 'cant have friend', 'cant have friends', 'cant have friendship', 'cant have company', 'cant have companionship', 'cant have love', 'cant have guidance', 'cant have support', "couldn't have boyfriend", "couldn't have girlfriend", "couldn't have wife", "couldn't have husband", "couldn't have partner", "couldn't have romance", "couldn't have friend", "couldn't have friends", "couldn't have friendship", "couldn't have company", "couldn't have companionship", "couldn't have love", "couldn't have guidance", "couldn't have support", 'could not have boyfriend', 'could not have girlfriend', 'could not have wife', 'could not have husband', 'could not have partner', 'could not have romance', 'could not have friend', 'could not have friends', 'could not have friendship', 'could not have company', 'could not have companionship', 'could not have love', 'could not have guidance', 'could not have support', "don't have boyfriend", "don't have girlfriend", "don't have wife", "don't have husband", "don't have partner", "don't have romance", "don't have friend", "don't have friends", "don't have friendship", "don't have company", "don't have companionship", "don't have love", "don't have guidance", "don't have support", 'do not have boyfriend', 'do not have girlfriend', 'do not have wife', 'do not have husband', 'do not have partner', 'do not have romance', 'do not have friend', 'do not have friends', 'do not have friendship', 'do not have company', 'do not have companionship', 'do not have love', 'do not have guidance', 'do not have support', 'dont have boyfriend', 'dont have girlfriend', 'dont have wife', 'dont have husband', 'dont have partner', 'dont have romance', 'dont have friend', 'dont have friends', 'dont have friendship', 'dont have company', 'dont have companionship', 'dont have love', 'dont have guidance', 'dont have support', "doesn't have boyfriend", "doesn't have girlfriend", "doesn't have wife", "doesn't have husband", "doesn't have partner", "doesn't have romance", "doesn't have friend", "doesn't have friends", "doesn't have friendship", "doesn't have company", "doesn't have companionship", "doesn't have love", "doesn't have guidance", "doesn't have support", 'does not have boyfriend', 'does not have girlfriend', 'does not have wife', 'does not have husband', 'does not have partner', 'does not have romance', 'does not have friend', 'does not have friends', 'does not have friendship', 'does not have company', 'does not have companionship', 'does not have love', 'does not have guidance', 'does not have support', 'missing boyfriend', 'missing girlfriend', 'missing wife', 'missing husband', 'missing partner', 'missing romance', 'missing friend', 'missing friends', 'missing friendship', 'missing company', 'missing companionship', 'missing love', 'missing guidance', 'missing support', 'miss boyfriend', 'miss girlfriend', 'miss wife', 'miss husband', 'miss partner', 'miss romance', 'miss friend', 'miss friends', 'miss friendship', 'miss company', 'miss companionship', 'miss love', 'miss guidance', 'miss support', 'missed boyfriend', 'missed girlfriend', 'missed wife', 'missed husband', 'missed partner', 'missed romance', 'missed friend', 'missed friends', 'missed friendship', 'missed company', 'missed companionship', 'missed love', 'missed guidance', 'missed support', 'misses boyfriend', 'misses girlfriend', 'misses wife', 'misses husband', 'misses partner', 'misses romance', 'misses friend', 'misses friends', 'misses friendship', 'misses company', 'misses companionship', 'misses love', 'misses guidance', 'misses support', 'lacking boyfriend', 'lacking girlfriend', 'lacking wife', 'lacking husband', 'lacking partner', 'lacking romance', 'lacking friend', 'lacking friends', 'lacking friendship', 'lacking company', 'lacking companionship', 'lacking love', 'lacking guidance', 'lacking support', 'lack boyfriend', 'lack girlfriend', 'lack wife', 'lack husband', 'lack partner', 'lack romance', 'lack friend', 'lack friends', 'lack friendship', 'lack company', 'lack companionship', 'lack love', 'lack guidance', 'lack support', 'lacks boyfriend', 'lacks girlfriend', 'lacks wife', 'lacks husband', 'lacks partner', 'lacks romance', 'lacks friend', 'lacks friends', 'lacks friendship', 'lacks company', 'lacks companionship', 'lacks love', 'lacks guidance', 'lacks support', 'lacked boyfriend', 'lacked girlfriend', 'lacked wife', 'lacked husband', 'lacked partner', 'lacked romance', 'lacked friend', 'lacked friends', 'lacked friendship', 'lacked company', 'lacked companionship', 'lacked love', 'lacked guidance', 'lacked support', 'lack of boyfriend', 'lack of girlfriend', 'lack of wife', 'lack of husband', 'lack of partner', 'lack of romance', 'lack of friend', 'lack of friends', 'lack of friendship', 'lack of company', 'lack of companionship', 'lack of love', 'lack of guidance', 'lack of support', 'without boyfriend', 'without girlfriend', 'without wife', 'without husband', 'without partner', 'without romance', 'without friend', 'without friends', 'without friendship', 'without company', 'without companionship', 'without love', 'without guidance', 'without support', 'wish boyfriend', 'wish girlfriend', 'wish wife', 'wish husband', 'wish partner', 'wish romance', 'wish friend', 'wish friends', 'wish friendship', 'wish company', 'wish companionship', 'wish love', 'wish guidance', 'wish support', 'wished boyfriend', 'wished girlfriend', 'wished wife', 'wished husband', 'wished partner', 'wished romance', 'wished friend', 'wished friends', 'wished friendship', 'wished company', 'wished companionship', 'wished love', 'wished guidance', 'wished support', 'wishes boyfriend', 'wishes girlfriend', 'wishes wife', 'wishes husband', 'wishes partner', 'wishes romance', 'wishes friend', 'wishes friends', 'wishes friendship', 'wishes company', 'wishes companionship', 'wishes love', 'wishes guidance', 'wishes support', 'wishing boyfriend', 'wishing girlfriend', 'wishing wife', 'wishing husband', 'wishing partner', 'wishing romance', 'wishing friend', 'wishing friends', 'wishing friendship', 'wishing company', 'wishing companionship', 'wishing love', 'wishing guidance', 'wishing support', 'lonely', 'alone', 'loneliness', 'loner',
 'lonesome', 'lonelier', 'loneliest', 'isolated', 'isolaton']


stopwords = ['a', 'about', 'above', 'after', 'again', 'against', 'ain', 'all', 'am', 'an', 'and', 'any', 'are', 'aren', "aren't", 'as', 'at', 'be', 'because', 'been', 'before', 'being', 'below', 'between', 'both', 'but', 'by', 'can', 'd', 'did', 'didn', 'do', 'does',  'doing', 'down', 'during', 'each', 'few', 
'for', 'from', 'further', 'had', 'hadn', "hadn't", 'has', 'hasn', "hasn't", 
 'he', "he'd", "he'll", 'her', 'here', 'hers', 'herself', "he's", 'him', 'himself', 'his', 'how', 
 'i', "i'd", 'if', "i'll", "i'm", 'in', 'into', 'is', 'isn', "isn't", 'it', "it'd", "it'll", "it's", 'its', 'itself', 
 "i've", 'just', 'll', 'm', 'ma', 'me', 'mightn', "mightn't", 'more', 'most',
  'mustn', "mustn't", 'my', 'myself',   'nor', 
  'now', 'o', 'of', 'off', 'on', 'once', 'only', 'or', 'other', 'our', 'ours', 
  'ourselves', 'out', 'over', 'own', 're', 's', 'same', 'shan', "shan't", 'she',
   "she'd", "she'll", "she's", 'should', 'shouldn', "shouldn't", "should've", 'so',
    'some', 'such', 't', 'than', 'that', "that'll", 'the', 'their', 'theirs', 'them', 
    'themselves', 'then', 'there', 'these', 'they', "they'd", "they'll", "they're", "they've", 
    'this', 'those', 'through', 'to', 'too', 'under', 'until', 'up', 've', 'very', 'was', 'wasn', "wasn't", 'we', 
    "we'd", "we'll", "we're", 'were', 'weren', "weren't", "we've", 'what', 'when',
     'where', 'which', 'while', 'who', 'whom', 'why', 'will', 'with', 'won', "won't", 
     'wouldn', "wouldn't", 'y',
 'you', "you'd", "you'll", 'your', "you're", 'yours', 'yourself', 'yourselves', "you've"]


record_limit = input("Enter the number of records to process (or press -1 to process all): ")

input_1 = int(input("Enter 1 to use unigram keywords, 2 for bigram keywords: "))


start_time = time.time()
count = 0
subreddit_count = {}
rows = []
with open(input_filename, 'r', encoding='utf-8') as infile, \
     open(output_filename, 'w', encoding='utf-8') as outfile:

    for i, line in enumerate(infile):
        if record_limit != '-1' and int(record_limit)
            if i >= record_limit:
                break
        record = json.loads(line)
        text = record.get("selftext", "").lower() + " " + record.get("title", "").lower()
        stop = set(stopwords)
        tokens = text.split()
        out_tokens = [t for t in tokens if t.lower() not in stop]
        text = ' '.join(out_tokens)
        found_keywords = [kw for kw in keywords if kw in text]

        #found_keywords = [kw for kw in keywords if kw in record.get("selftext", "").lower().split() or kw in record.get("title", "").lower().split()]
        #found_keywords = [kw for kw in keywords if kw in record.get("selftext", "").lower() or kw in record.get("title", "").lower()]
        subreddit = record.get("subreddit", "unknown")
        subreddit_count[subreddit] = subreddit_count.get(subreddit, 0) + 1
        if not any(found_keywords):
            continue
       # print(f"Found keywords {found_keywords} in record {i}")
        count+=1
        #if count>20:
        #    break
        filtered_record = {k: record.get(k, None) for k in keys_to_keep}
        filtered_record["found_keywords"] = found_keywords
        json_line = json.dumps(filtered_record)
        outfile.write(json_line + "\n")
        row = [record.get(k, None) for k in keys_to_keep] + [", ".join(found_keywords)]
        rows.append(row)

df = pd.DataFrame(rows, columns=keys_to_keep + ["found_keywords"])
df.to_excel(output_filename_excel, index=False) 
end_time = time.time()
print(f"Processing completed in {end_time - start_time:.2f} seconds")
print("Total records identified as lonely", count)

#with open("/intermediate/all_subreddit_count.json", 'w', encoding='utf-8') as scfile:
#    json.dump(subreddit_count, scfile, indent=2)
#print("Subreddit counts:", subreddit_count)