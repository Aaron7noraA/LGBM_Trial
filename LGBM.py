import lightgbm as lgb
from sklearn import metrics
from sklearn.metrics import mean_squared_error
from sklearn. datasets import load_iris
from sklearn.model_selection import train_test_split

import pandas as pd
from sklearn.metrics import accuracy_score
import optuna 

import argparse
import sys



def load_data():
    target = None
    data = None

    for QP in [22, 27, 32, 37]:
        file_name = f"CsvResult/RaceHorses_QP{QP}_F3.csv"  # Fixed typo here
        df = pd.read_csv(file_name)
        
        df['Split_Mode'] = df['Split_Mode'].replace(1, 0)
        df['Split_Mode'] = df['Split_Mode'].replace(2, 1)
        df['Split_Mode'] = df['Split_Mode'].replace(3, 2)
        df['Split_Mode'] = df['Split_Mode'].replace(4, 3)
        df['Split_Mode'] = df['Split_Mode'].replace(2000, 4)
        
        if QP == 22:
            target = df['Split_Mode']  # Set target for QP 22
            data = df.drop(columns=['Split_Mode'])  # Drop target column from the data
        else:
            target = pd.concat([target, df['Split_Mode']], axis=0)  # Corrected concatenate method
            data = pd.concat([data, df.drop(columns=['Split_Mode'])], axis=0)  # Concatenate feature data
    
    return data, target

def train_model():
    pass

def evaluate_model():
    pass

def save_model():
    pass



def parse_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--model_path', type=str, default="model.txt")

    args = parser.parse_args(argv)

    return args

def main(argv):
    args = parse_args(argv)
    X, y = load_data()
    num_classes = len(set(y))
    X_train, X_valid, y_train, y_valid = train_test_split(X, y, test_size=0.2, random_state=42)

    # def objective(trial):
    params = {
        'objective': 'multiclass',
        'num_class': num_classes,
        'metric': 'multi_logloss',
        'verbosity': -1,
        'boosting_type': 'gbdt',
        'learning_rate': 0.3,
        'num_leaves': 150,
        'max_depth': 15,
        'min_child_samples': 50,
        'subsample': 1.0,
        'colsample_bytree':1.0,
    }


    if not args.test: 
        dtrain = lgb.Dataset(X_train, label=y_train)
        dvalid = lgb.Dataset(X_valid, label=y_valid, reference=dtrain)
        model = lgb.train(params, dtrain, valid_sets = dvalid, num_boost_round = 20)
        
        model.save_model(args.model_path)
    else:
        model = lgb.Booster(model_file=args.model_path)
    y_pred = model.predict(X_valid).argmax(axis=1)
    print(accuracy_score(y_valid, y_pred))


if __name__ == "__main__":
    main(sys.argv[1:])