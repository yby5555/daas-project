# 环境部署

## pipenv安装

1. linux 

```shell
pip install pipenv
```

2. mac

  ```shell
  brew install pipenv
  ```

## 创建虚拟环境

1. 在项目目录中创建 virtualenv
```shell
PIPENV_VENV_IN_PROJECT=1 pipenv --python 3.8
```

2. 如果已有Pipfile
```shell
PIPENV_VENV_IN_PROJECT=1 pipenv install
```

## 激活虚拟环境

```shell
pipenv shell
```

## 运行

```shell
python run.py
```



# 测试环境测试流程

1. 分支管理
```shell
# 切换到dev分支
git checkout dev
# 获取远程仓库更新
git fetch
# dev同步master分支
git reset --hard master
# 合并需要测试的远程功能分支到dev分支
git merge origin/ftr-xxx
```

2. 接口测试
> 激活虚拟环境，进入ipython
```shell
pipenv shell

ipython
```
> 测试请求
```python
from scripts.test_internal_api import test_request

endpoint = 'industrial_merchants/innovation_ability/merchants_metrics/search'
params = {
    'matchKeyword': '广州探迹科技有限公司', 
    'keywordType': 'name'
}
test_request(endpoint, params)
```
> 响应
```python
{'stat': 1,
 'data': {'name': '广州探迹科技有限公司',
  'socialCreditCode': '91440106MA59D6GP8F',
  'regNumber': '440106001554767',
  'legalRepresentative': '黎展',
  'foundTime': '2016-06-02',
  'address': {'value': '广州市番禺区小谷围街青蓝街26号503',
   'province': '广东省',
   'city': '广州市',
   'district': '番禺区'},
  'innovationAbility': {'inventionPatentGrade': 'S',
   'patentGrowthRateGrade': 'B',
   'patentLayoutGrade': 'B',
   'techQualificationGrade': 'A',
   'industrialLayoutGrade': 'C',
   'industryReputationGrade': 'A'},
  'innovationAbilityGrade': 'A',
  'nameId': '37622fe9314536df'}}
```
