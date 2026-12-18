def test_words(tokenizer):
    assert tokenizer.words("Win a FREE iPhone!!!") == ["win", "free", "iphone"]


def test_stopwords_and_short_words(tokenizer):
    assert tokenizer.words("I am at the ok bus") == ["bus"]


def test_repeated_letters(tokenizer):
    assert tokenizer.words("freeeee") == ["free"]


def test_pairs(tokenizer):
    assert tokenizer.tokens("click here now please", 2) == ["click", "please", "click_please"]
