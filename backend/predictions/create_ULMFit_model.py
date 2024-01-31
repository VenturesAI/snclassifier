from fastai.text.all import *
import pandas as pd
from transformers import BertForSequenceClassification, BertTokenizerFast , Trainer
from transformers import TrainingArguments
from sklearn.model_selection import train_test_split
import torch
#from transformers import BertTokenizer, BertForSequenceClassification

CSV_FILE_PATH = "/content/ready_merged_comments.csv"

comments = pd.read_csv(CSV_FILE_PATH)


def preprocess_data(df):
    #delete empty rows, delete duplicates
    df = df.dropna().drop_duplicates()

    df["Comment"] = df["Comment"].str.lower()
    df["Comment"] = df["Comment"].str.replace(r'#\w+', '').str.replace(r'http\S+', '').str.replace(r'@\w+', '')
    df['Sentiment'] = df['Sentiment'].astype(int)
    # Defining list of Abbreviations to be expanded to its original form
    abbreviations = {'fyi': 'for your information',
                 'lol': 'laugh out loud',
                 'loza': 'laughs out loud',
                 'lmao': 'laughing',
                 'rofl': 'rolling on the floor laughing',
                 'vbg': 'very big grin',
                 'xoxo': 'hugs and kisses',
                 'xo': 'hugs and kisses',
                 'brb': 'be right back',
                 'tyt': 'take your time',
                 'thx': 'thanks',
                 'abt': 'about',
                 'bf': 'best friend',
                 'diy': 'do it yourself',
                 'faq': 'frequently asked questions',
                 'fb': 'facebook',
                 'idk': 'i don\'t know',
                 'asap': 'as soon as possible',
                 'syl': 'see you later',
                 'nvm': 'never mind',
                 'frfr':'for real for real',
                 'istg':'i swear to god',}


    for short_form, full_form in abbreviations.items(): # Expanding the Abbreviations
        df["Comment"] = df["Comment"].str.replace(short_form, full_form)
    df = df.sample(frac=1, random_state=42)
    return df

comment_2 = preprocess_data(comments)
df_lm = comment_2


torch.cuda.empty_cache()

# load the transformers bert model and bert tokenizer
model = BertForSequenceClassification.from_pretrained('bert-base-multilingual-uncased', num_labels=3)
tokenizer = BertTokenizerFast.from_pretrained('bert-base-multilingual-uncased')

# assuming you have a pandas dataframe with columns ['comment', 'sentiment']
# convert into list for processing
comments = df_lm['Comment'].tolist()
sentiments = df_lm['Sentiment'].tolist()

# split your data into train and validation
train_comments, val_comments, train_labels, val_labels = train_test_split(comments, sentiments, test_size=0.2)

# use bert tokenizer to encode the comments for bert
train_encodings = tokenizer(train_comments, truncation='longest_first', padding='max_length')
val_encodings = tokenizer(val_comments, truncation='longest_first', padding='max_length')

# prepare the data for pytorch
class dataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.labels)

train_dataset = dataset(train_encodings, train_labels)
val_dataset = dataset(val_encodings, val_labels)

# fine-tuning the model
training_args = TrainingArguments(
    output_dir='./results',
    num_train_epochs=5,
    per_device_train_batch_size=30,
    per_device_eval_batch_size=30,
    warmup_steps=500,
    weight_decay=0.01,
    logging_dir='./logs',
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset
)

trainer.train()

# save your model
torch.save(model.state_dict(), './model')
