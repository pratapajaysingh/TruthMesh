from app.validators.numerical import check

def test_wrong(): assert check('200 out of 1000 students represent 40%.')[0]=='fail'
def test_right(): assert check('200 out of 1000 students represent 20%.')[0]=='pass'
def test_zero(): assert check('2 out of 0 represents 20%.')[0]=='fail'
def test_no_ratio(): assert check('A study was published.')[0]=='not_applicable'
def test_commas(): assert check('200 out of 1,000 students represent 20%.')[0]=='pass'
