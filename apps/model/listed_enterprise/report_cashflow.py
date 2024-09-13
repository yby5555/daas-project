#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
    report_cashflow.py
    ~~~~~~~~~~~~~~~~~~~~~~~
    

    
    :author: MartinFang
    :copyright: (c) 2024, Tungee
    :date created: 2024-09-13, 17:57:44
    :python version: 3.7
"""

from apps.model.base import Base


class ReportCashflow(Base):
    """
    上市企业财报现金流量表
    * `_id` (str)
    * `name` (str) - 企业名
    * `nameId` (str) - 企业id
    * `socialCreditCode` (str) - 统一社会信用代码
    * `reportStockCode` (str) - 股票代码
    * `shortName` (str) - 股票代码
    * `reportDate` (str) 报告期
    * `reportName` (str) - 财报名称
    * `operatingCashflow` (dict) - 经营活动产生的现金流量
        * `salesServices` (float) 销售商品、提供劳务收到的现金
        * `depInterbkAdd` (float) 客户存款和同业存放款项净增加额
        * `loanPbcAdd` (float) 向中央银行借款净增加额
        * `ofiBfAdd` (float) 向其他金融机构拆入资金净增加额
        * `recvOrigPrem` (float) 收到原保险合同保费取得的现金
        * `recvReins` (float) 收到再保险业务现金净额
        * `insInvAdd` (float) 保户储金及投资款净增加额
        * `tfaAdd` (float) 处置交易性金融资产净增加额
        * `intComRecv` (float) 收取利息、手续费及佣金的现金
        * `borrowFundAdd` (float) 拆入资金净增加额
        * `loanAdvRed` (float) 发放贷款及垫款的净减少额
        * `repoBusAdd` (float) 回购业务资金净增加额
        * `taxRefundRecv` (float) 收到的税收返还
        * `receiveOtherOperate` (float) 收到其他与经营活动有关的现金
        * `opInFlowOth` (float) 经营活动现金流入的其他项目
        * `opInFlowBal` (float) 经营活动现金流入的平衡项目
        * `totalOpInFlow` (float) **经营活动现金流入小计**
        * `buyServices` (float) 购买商品、接受劳务支付的现金
        * `loanAdvAdd` (float) 客户贷款及垫款净增加额
        * `pbcInterbkAdd` (float) 存放中央银行和同业款项净增加额
        * `origCompPay` (float) 支付原保险合同赔付等款项的现金
        * `intComPay` (float) 支付利息、手续费及佣金的现金
        * `payPolicyBonus` (float) 支付保单红利的现金
        * `staffPay` (float) 支付给职工以及为职工支付的现金
        * `allTaxPay` (float) 支付的各项税费
        * `payOthOperate` (float) 支付其他与经营活动有关的现金
        * `operateOutflowOther` (float) 经营活动现金流出的其他项目
        * `opOutFlowBal` (float) 经营活动现金流出的平衡项目
        * `opOutFlow` (float) **经营活动现金流出小计**
        * `opNetCashOth` (float) 经营活动产生的现金流量净额其他项目
        * `operateNetCashBalance` (float) 经营活动产生的现金流量净额平衡项目
        * `netCashOperate` (float) **经营活动产生的现金流量净额**
        * `otherFinToolAdd` (float) 购买、处置或发行其他金融工具净增加额
        * `underwriteSec` (float) 承销证券收到的现金净额
        * `receiveAgentTrade` (float) 代理买卖证券收到的现金净额
        * `buyResaleRecv` (float) 买入返售金融资产收到的现金
        * `agncyUW` (float) 代理承销证券收到的现金净额
        * `tradeSettleAdd` (float) 客户交易结算资金增加
        * `dirInvAdd` (float) 直接投资经营资金增加
        * `buyResalePay` (float) 买入返售金融资产支付的现金净额
        * `tfaRed` (float) 处置交易性金融资产的净减少额
        * `otherFinToolRed` (float) 购买、处置或发行其他金融工具净减少额
        * `borrowFundReduce` (float) 拆入资金净减少额
        * `tradeSettleRed` (float) 客户交易结算资金减少
        * `directInvestRed` (float) 直接投资经营资金减少
        * `lendFundAdd` (float) 拆出资金净增加额
        * `repoBizRed` (float) 回购业务资金净减少额
        * `payAgentTrade` (float) 代理买卖证券支付的现金净额（净减少额）
        * `tradeFinAssetRecv` (float) 收到交易性金融资产现金净额
        * `bankSecLendAdd` (float) 银行业务及证券业务拆借资金净增加额
        * `pbcInterbankRed` (float) 存放中央银行和同业款项净减少额
        * `bankSecRepoAdd` (float) 银行及证券业务卖出回购资金净增加额
        * `bankSecResaleRed` (float) 银行及证券业务买入返售资金净减少额
        * `payReins` (float) 支付再保险业务现金净额
        * `bankSecurityLendReduce` (float) 银行业务及证券业务拆借资金净减少额
        * `bankSecResaleAdd` (float) 银行业务及证券业务买入返售资金净增加额
        * `bankSecRepoRed` (float) 银行业务及证券业务卖出回购资金净减少额
        * `insuredInvestRed` (float) 保户储金及投资款净减少额
        * `tradeFinAssetPay` (float) 支付交易性金融资产现金净额
        * `depositIofiOther` (float) 客户存款和同业及其他金融机构存放款项净增加额
        * `custDepAdd` (float) 其中:客户存款净增加额
        * `iofiAdd` (float) 其中:同业及其他金融机构存放款项净增加额
        * `pbcIofiRed` (float) 存放中央银行和同业款项及其他金融机构净减少额
        * `depPbcRed` (float) 其中:存放中央银行款项净减少额
        * `depIofiRed` (float) 其中:存放同业及其他金融机构款项净减少额
        * `borrowRepoAdd` (float) 拆入资金及卖出回购金融资产款净增加额
        * `sellRepoAdd` (float) 其中:卖出回购金融资产款净增加额
        * `lendResaleRed` (float) 拆出资金及买入返售金融资产净减少额
        * `lendFundRed` (float) 其中:拆出资金净减少额
        * `buyResaleRed` (float) 其中:买入返售金融资产净减少额
        * `netCd` (float) 存款证净额
        * `tradeFinLiabAdd` (float) 交易性金融负债净增加额
        * `recvInterest` (float) 其中:收取利息的现金
        * `commRecv` (float) 其中:收取手续费及佣金的现金
        * `mortgAssetDisposal` (float) 处置抵债资产收到的现金
        * `writeOffLoanWdr` (float) 收回的已于以前年度核销的贷款
        * `loanPbcRed` (float) 向中央银行借款净减少额
        * `pbcIofiAdd` (float) 存放中央银行和同业及其他金融机构款项净增加额
        * `depPbcAdd` (float) 其中:存放中央银行款项净增加额
        * `depositIofiAdd` (float) 其中:存放同业及其他金融机构款项净增加额
        * `interbkOthRed` (float) 同业及其他机构存放款减少净额
        * `cdIssRed` (float) 已发行存款证净减少额
        * `lendResAdd` (float) 拆出资金及买入返售金融资产净增加额
        * `resaleBuyAdd` (float) 其中:买入返售金融资产净增加额
        * `borrowRepoRed` (float) 拆入资金及卖出回购金融资产款净减少额
        * `sellRepoRed` (float) 其中:卖出回购金融资产净减少额
        * `tradeFinAssetAdd` (float) 交易性金融资产净增加额
        * `tradeFinLiabReduce` (float) 交易性金融负债净减少额
        * `interestPayCash` (float) 其中:支付利息的现金
        * `commPay` (float) 其中:支付手续费及佣金的现金
        * `finLeaseBuy` (float) 购买融资租赁资产支付的现金
        * `accRecAdd` (float) 应收账款净增加额
        * `recvDivdndProfit` (float) 其中:分得股利或利润所收到的现金
        * `disposalSubsidiaryJoint` (float) 处置子公司、联营企业及合营企业投资及其他企业收到的现金
    * `investingCashflow` (dict) - 投资活动产生的现金流量
        * `withdrawInvest` (float) 收回投资收到的现金
        * `invInc` (float) 取得投资收益收到的现金
        * `disposalLongAsset` (float) 处置固定资产、无形资产和其他长期资产收回的现金净额
        * `disposalSubsidiary` (float) 处置子公司及其他营业单位收到的现金
        * `pledTDReduce` (float) 减少质押和定期存款所收到的现金
        * `othInvRecv` (float) 收到的其他与投资活动有关的现金
        * `investInflowOther` (float) 投资活动现金流入的其他项目
        * `invInFlowBal` (float) 投资活动现金流入的平衡项目
        * `totalInvestInflow` (float) **投资活动现金流入小计**
        * `consLongAsset` (float) 购建固定资产、无形资产和其他长期资产支付的现金
        * `investPayCash` (float) 投资支付的现金
        * `pledLoanAdd` (float) 质押贷款净增加额
        * `obtainSubsidiaryOther` (float) 取得子公司及其他营业单位支付的现金净额
        * `pledTDAdd` (float) 增加质押和定期存款所支付的现金
        * `othInvPay` (float) 支付其他与投资活动有关的现金
        * `investOutflowOther` (float) 投资活动现金流出的其他项目
        * `investOutflowBalance` (float) 投资活动现金流出的平衡项目
        * `totalInvOutFlow` (float) **投资活动现金流出小计**
        * `investNetCashOther` (float) 投资活动产生的现金流量净额其他项目
        * `invNetCashBal` (float) 投资活动产生的现金流量净额平衡项目
        * `netCashInv` (float) **投资活动产生的现金流量净额**
        * `acceptInvestCash` (float) 吸收投资收到的现金
        * `subsidiaryInvest` (float) 其中:子公司吸收少数股东投资收到的现金
        * `loanCashRecv` (float) 取得借款收到的现金
        * `bondIss` (float) 发行债券收到的现金
        * `otherFinRecv` (float) 收到的其他与筹资活动有关的现金
        * `financeInflowOther` (float) 筹资活动现金流入的其他项目
        * `finInFlowBal` (float) 筹资活动现金流入的平衡项目
        * `totalFinInflow` (float) **筹资活动现金流入小计**
        * `debtCashPay` (float) 偿还债务所支付的现金
        * `assignDividendProfit` (float) 分配股利、利润或偿付利息支付的现金
        * `subsidiaryDividend` (float) 其中:子公司支付给少数股东的股利、利润
        * `buySubsidiaryEq` (float) 购买子公司少数股权而支付的现金
        * `payOtherFinance` (float) 支付的其他与筹资活动有关的现金
        * `subCashRed` (float) 其中:子公司减资支付给少数股东的现金
        * `finOutFlowOth` (float) 筹资活动现金流出的其他项目
        * `financeOutflowBalance` (float) 筹资活动现金流出的平衡项目
        * `totalFinOutFlow` (float) **筹资活动现金流出小计**
        * `finNetCashOth` (float) 筹资活动产生的现金流量净额其他项目
        * `financeNetCashBal` (float) 筹资活动产生的现金流量净额平衡项目
        * `netCashFinance` (float) **筹资活动产生的现金流量净额**
        * `rateChangeEffect` (float) **汇率变动对现金及现金等价物的影响**
        * `cceAddOth` (float) 现金及现金等价物净增加额其他项目
        * `cceAddBal` (float) 现金及现金等价物净增加额平衡项目
        * `cceAdd` (float) **现金及现金等价物净增加额**
        * `begCce` (float) 加:期初现金及现金等价物余额
        * `endCceOther` (float) 期末现金及现金等价物余额其他项目
        * `endCceBal` (float) 期末现金及现金等价物余额平衡项目
        * `endCce` (float) **期末现金及现金等价物余额**
        * `disAFSAdd` (float) 处置可供出售金融资产净增加额
        * `disposalAfaReduce` (float) 处置可供出售金融资产净减少额
        * `insPl` (float) 保户质押贷款净增加额
        * `subOthPur` (float) 收购子公司及其他营业单位支付的现金净额
        * `disposalSubsidiaryOut` (float) 处置子公司及其他营业单位流出的现金净额
    * `financingCashflow` (dict) - 筹资活动产生的现金流量
        * `recvSellRepo` (float) 收到卖出回购金融资产款现金净额
        * `sellRepoPay` (float) 支付卖出回购金融资产款现金净额
        * `subBndIss` (float) 其中:发行次级债券所收到的现金
        * `othBondIss` (float) 收到其他与筹资活动有关的现金
        * `issueCd` (float) 发行存款证
        * `receiveAddEquity` (float) 增加股本所收到的现金
        * `bondIntPay` (float) 偿付债券利息支付的现金
        * `issueSharesExpense` (float) 股份发行支付的费用
    * `supplementaryInfo` (dict) - 补充资料
        * `netProfit` (float) 净利润
        * `minorInterest` (float) 少数股东损益
        * `assImp` (float) 资产减值准备
        * `faIrDep` (float) 固定资产和投资性房地产折旧
        * `oilGasBioDepr` (float) 其中:固定资产折旧、油气资产折耗、生产性生物资产折旧
        * `irDepr` (float) 投资性房地产折旧
        * `iaAmortize` (float) 无形资产摊销
        * `lpeAmortize` (float) 长期待摊费用摊销
        * `defIncAmor` (float) 递延收益摊销
        * `prepaidExpReduce` (float) 待摊费用的减少
        * `accExpAdd` (float) 预提费用的增加
        * `disposalLongAssetLoss` (float) 处置固定资产、无形资产和其他长期资产的损失
        * `fasScrapLoss` (float) 固定资产报废损失
        * `fairValueLoss` (float) 公允价值变动损失
        * `finExpense` (float) 财务费用
        * `invLoss` (float) 投资损失
        * `defTax` (float) 递延所得税
        * `dtAssetRed` (float) 其中:递延所得税资产减少
        * `dtLiabAdd` (float) 递延所得税负债增加
        * `predictLiabAdd` (float) 预计负债的增加
        * `inventoryRed` (float) 存货的减少
        * `opRecvRed` (float) 经营性应收项目的减少
        * `operatePayableAdd` (float) 经营性应付项目的增加
        * `otherValues` (float) 其他
        * `opNetCashOthNote` (float) 经营活动产生的现金流量净额其他项目
        * `opNetCashBalNote` (float) 经营活动产生的现金流量净额平衡项目
        * `netCashOperateNote` (float) **经营活动产生的现金流量净额**
        * `debtToCap` (float) 债务转为资本
        * `convertBond1Year` (float) 一年内到期的可转换公司债券
        * `finLeaseObt` (float) 融资租入固定资产
        * `uninvolveInvestFinOther` (float) 不涉及现金收支的投资和筹资活动金额其他项目
        * `endCash` (float) 现金的期末余额
        * `beginCash` (float) 减:现金的期初余额
        * `endCashEq` (float) 加:现金等价物的期末余额
        * `beginCashEq` (float) 减:现金等价物的期初余额
        * `cceAddOtherNote` (float) 现金及现金等价物净增加额其他项目
        * `cceBalNote` (float) 现金及现金等价物净增加额平衡项目
        * `cceAddNote` (float) **现金及现金等价物的净增加额**
        * `opinionType` (string) 审计意见(境内)
        * `solOpTy` (string) 审计意见(境外)
        * `iaLpeAmor` (float) 无形资产及长期待摊费用等摊销
        * `longAssAmor` (float) 长期资产摊销
        * `exchLoss` (float) 汇兑损失
        * `tradeFinAssetRed` (float) 交易性金融资产的减少
        * `afaRed` (float) 可供出售金融资产的减少
        * `fbOperateNetCashOther` (float) 经营活动产生的现金流量净额其他项目
        * `fbOperateNetCashBalance` (float) 经营活动产生的现金流量净额平衡项目
        * `fbNetCashOperate` (float) **经营活动产生的现金流量净额**
        * `stkCceAddOth` (float) 现金及现金等价物净增加额其他项目
        * `fbCceAddBal` (float) 现金及现金等价物净增加额平衡项目
        * `stkCceAdd` (float) **现金及现金等价物的净增加额**
        * `predLiabProv` (float) 计提预计负债
        * `extractInsuranceReserve` (float) 提取的保险责任准备金
        * `extractUnexpireRes` (float) 提取的未到期的责任准备金
        * `fixAssDepr` (float) 其中:固定资产折旧
        * `finAssetRed` (float) 金融性资产的减少
        * `insOpNetCashOth` (float) 经营活动产生的现金流量净额其他项目
        * `fbOpNetCashBal` (float) 经营活动产生的现金流量净额平衡项目
        * `fbNetCashOp` (float) **经营活动产生的现金流量净额**
        * `fbCceAddOth` (float) 现金及现金等价物净增加额其他项目
        * `fbCceAddBalance` (float) 现金及现金等价物净增加额平衡项目
        * `fbCceAdd` (float) **现金及现金等价物的净增加额**
        * `invImpProv` (float) 计提投资减值准备
        * `invImpairTrans` (float) 转回投资减值准备
        * `loanImpairProv` (float) 计提贷款减值准备
        * `othAssImp` (float) 计提其他资产减值准备
        * `receiveWriteoff` (float) 收到已核销款项
        * `bondInterestExpense` (float) 发行债券利息支出
        * `loanRed` (float) 贷款的减少
        * `depositAdd` (float) 存款的增加
        * `lendAdd` (float) 拆借款项的净增加
        * `finLiabAdd` (float) 金融性负债的增加
    """

    COL_NAME = 'eastmoney_stock_report'

    class Field:
        _id = '_id'
        name = 'name'
        nameId = 'nameId'
        socialCreditCode = 'socialCreditCode'
        reportStockCode = 'reportStockCode'
        shortName = 'shortName'
        reportDate = 'reportDate'
        reportName = 'reportName'
        operatingCashflow = 'operatingCashflow'
        investingCashflow = 'investingCashflow'
        financingCashflow = 'financingCashflow'
        supplementaryInfo = 'supplementaryInfo'
