#Here you will find method get_youtube_predictions(comments) which requires as imput pandas DataFrame with column "Comment".
#As output you will get tensor with predictions, where 0 - negative comment, 1 - neutral, 2 -positive.
# import necessary libraries
import pandas as pd
import numpy as np
import torch
from transformers import BertForSequenceClassification, BertTokenizerFast, BertConfig
import gc 

# Prepare data for test.
#phrases = ["Да и вообще он мне не нравится, говно какое-то", "Это изумительный товар, всем советую его покупать!", "У нас прорвало трубу! Управляющая компания говнюки! Я на вас в суд подам!!", "Я тебе ничего не продам, ты, урод!", "Гендиром был назначен управляющий компанией тарабар тв."]
#df = pd.DataFrame({"Comment": phrases})

def get_youtube_predictions(df, batch_size=2):
    # Dataframe cleaning
    df["Comment"] = df["Comment"].str.replace(r'#\w+', '').str.replace(r'http\S+', '').str.replace(r'@\w+', '')
    # initialize the model
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = BertForSequenceClassification.from_pretrained('bert-base-multilingual-uncased', num_labels=3).to(device)
    tokenizer = BertTokenizerFast.from_pretrained('bert-base-multilingual-uncased')

    comments = df['Comment'].tolist()
    # load the trained weights
    model.load_state_dict(torch.load('backend/predictions/models/model/torch_model', map_location = device))

    # set the model to evaluate mode to deactivate the dropout modules
    model.eval()

    num_batches = (len(comments) + batch_size - 1) // batch_size
    predicted_categories = []
    with torch.no_grad():
        for i in range(num_batches):
            batch_comments = comments[i * batch_size: (i + 1) * batch_size]
            inputs = tokenizer(batch_comments, return_tensors="pt", truncation='longest_first', padding='max_length').to(device)
            outputs = model(**inputs)
            _, batch_predicted_categories = torch.max(outputs.logits, dim=1)
            predicted_categories.extend(batch_predicted_categories.tolist())
            # delete the used variables to free up GPU memory
            del inputs, outputs, batch_predicted_categories
            gc.collect()
            torch.cuda.empty_cache()

    df["Predictions"] = predicted_categories
    #print(df.head())

    return df

# Test the method
#get_youtube_predictions(df)