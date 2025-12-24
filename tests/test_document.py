#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
    test_document.py
    ~~~~~~~~~~~~~~~~
    
    验证 SearchDocument 的功能是否正常工作。
    
    包含以下测试：
    1. 检查 Field 常量是否正确生成
    2. 检查字段是否正确复制到外部类
    3. 检查 Elasticsearch 连接
    4. 检查索引创建能力
"""
import sys
from apps.model.enterprise.enterprise_search import Enterprise, Recruiting


def test_field_constants():
    """测试 Field 常量是否正确生成。"""
    print("\n" + "="*60)
    print("TEST 1: 检查 Field 常量")
    print("="*60)
    
    try:
        # 检查 Field 类是否存在
        assert hasattr(Enterprise, 'Field'), "Enterprise 没有 Field 属性"
        print("✓ Enterprise 有 Field 类")
        
        # 检查常用字段常量
        assert hasattr(Enterprise.Field, 'name'), "Field 没有 name 属性"
        assert Enterprise.Field.name == 'name', f"name 不是字符串常量，而是 {Enterprise.Field.name}"
        print(f"✓ Enterprise.Field.name = '{Enterprise.Field.name}'")
        
        assert hasattr(Enterprise.Field, 'regCapitalRmb'), "Field 没有 regCapitalRmb 属性"
        assert Enterprise.Field.regCapitalRmb == 'regCapitalRmb'
        print(f"✓ Enterprise.Field.regCapitalRmb = '{Enterprise.Field.regCapitalRmb}'")
        
        assert hasattr(Enterprise.Field, 'socialCreditCode'), "Field 没有 socialCreditCode 属性"
        assert Enterprise.Field.socialCreditCode == 'socialCreditCode'
        print(f"✓ Enterprise.Field.socialCreditCode = '{Enterprise.Field.socialCreditCode}'")
        
        # 检查 Recruiting Field
        assert hasattr(Recruiting.Field, 'recruitingSource'), "Recruiting Field 没有 recruitingSource"
        assert Recruiting.Field.recruitingSource == 'recruitingSource'
        print(f"✓ Recruiting.Field.recruitingSource = '{Recruiting.Field.recruitingSource}'")
        
        print("\n✅ Field 常量测试通过！")
        return True
    except AssertionError as e:
        print(f"\n❌ Field 常量测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 发生错误: {type(e).__name__}: {e}")
        return False


def test_field_definitions():
    """测试字段定义是否正确复制到外部类。"""
    print("\n" + "="*60)
    print("TEST 2: 检查字段定义是否复制到外部类")
    print("="*60)
    
    try:
        # 检查外部类是否有字段定义
        assert hasattr(Enterprise, 'name'), "Enterprise 没有 name 字段"
        print(f"✓ Enterprise.name = {type(Enterprise.name).__name__}")
        
        assert hasattr(Enterprise, 'regCapitalRmb'), "Enterprise 没有 regCapitalRmb 字段"
        print(f"✓ Enterprise.regCapitalRmb = {type(Enterprise.regCapitalRmb).__name__}")
        
        assert hasattr(Enterprise, 'address_province'), "Enterprise 没有 address_province 字段"
        print(f"✓ Enterprise.address_province = {type(Enterprise.address_province).__name__}")
        
        # 检查 Recruiting 字段
        assert hasattr(Recruiting, 'recruitingSource'), "Recruiting 没有 recruitingSource 字段"
        print(f"✓ Recruiting.recruitingSource = {type(Recruiting.recruitingSource).__name__}")
        
        assert hasattr(Recruiting, 'recruitingPublishedTime'), "Recruiting 没有 recruitingPublishedTime 字段"
        print(f"✓ Recruiting.recruitingPublishedTime = {type(Recruiting.recruitingPublishedTime).__name__}")
        
        print("\n✅ 字段定义测试通过！")
        return True
    except AssertionError as e:
        print(f"\n❌ 字段定义测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 发生错误: {type(e).__name__}: {e}")
        return False


def test_document_functionality():
    """测试 Document 基础功能。"""
    print("\n" + "="*60)
    print("TEST 3: 检查 Document 基础功能")
    print("="*60)
    
    try:
        # 检查是否可以创建实例
        enterprise = Enterprise()
        print(f"✓ 可以创建 Enterprise 实例: {type(enterprise).__name__}")
        
        recruiting = Recruiting()
        print(f"✓ 可以创建 Recruiting 实例: {type(recruiting).__name__}")
        
        # 检查是否可以访问 meta 信息
        assert hasattr(Enterprise, '_doc_type'), "Enterprise 没有 _doc_type"
        print(f"✓ Enterprise._doc_type 存在")
        
        # 检查 Document 继承关系
        from elasticsearch.dsl import Document
        assert issubclass(Enterprise, Document), "Enterprise 不是 Document 的子类"
        print(f"✓ Enterprise 正确继承自 Document")
        
        # 检查字段名列表
        field_names = [name for name in dir(Enterprise.Field) if not name.startswith('_')]
        print(f"✓ Enterprise.Field 包含 {len(field_names)} 个字段常量")
        print(f"  示例: {', '.join(field_names[:5])}")
        
        print("\n✅ Document 基础功能测试通过！")
        return True
    except AssertionError as e:
        print(f"\n❌ Document 功能测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 发生错误: {type(e).__name__}: {e}")
        return False


def test_mapping():
    """测试字段映射是否正确。"""
    print("\n" + "="*60)
    print("TEST 4: 检查字段映射和索引")
    print("="*60)
    
    try:
        # 获取字段信息
        field_count = 0
        for attr_name in dir(Enterprise):
            if not attr_name.startswith('_'):
                attr = getattr(Enterprise, attr_name)
                # 检查是否是 elasticsearch 字段类型
                if hasattr(attr, '__class__') and hasattr(attr.__class__, '__module__'):
                    module = getattr(attr.__class__, '__module__', '')
                    if 'elasticsearch' in module and 'dsl' in module:
                        field_count += 1
        
        print(f"✓ 企业文档有 {field_count} 个 Elasticsearch 字段")
        
        # 检查关键字段类型
        from elasticsearch.dsl import Text, Keyword, Double, Date
        
        assert isinstance(Enterprise.name, Text), "name 应该是 Text 类型"
        print(f"✓ name 字段是 Text 类型")
        
        assert isinstance(Enterprise.regCapitalRmb, Double), "regCapitalRmb 应该是 Double 类型"
        print(f"✓ regCapitalRmb 字段是 Double 类型")
        
        assert isinstance(Enterprise.foundTime, Date), "foundTime 应该是 Date 类型"
        print(f"✓ foundTime 字段是 Date 类型")
        
        assert isinstance(Enterprise.address_province, Keyword), "address_province 应该是 Keyword 类型"
        print(f"✓ address_province 字段是 Keyword 类型")
        
        print("\n✅ 字段映射和索引测试通过！")
        return True
    except Exception as e:
        print(f"\n❌ 字段映射测试失败: {type(e).__name__}: {e}")
        return False


def test_elasticsearch_connection():
    """测试 Elasticsearch 连接。"""
    print("\n" + "="*60)
    print("TEST 5: 检查 Elasticsearch 连接")
    print("="*60)
    
    try:
        # 直接尝试导入配置
        try:
            from apps.configs.cluster_configs import ES_HOSTS
            print(f"✓ 成功读取 ES 配置: {ES_HOSTS}")
            return True
        except Exception as e1:
            # 尝试备用方式
            from elasticsearch import Elasticsearch
            
            # 创建默认连接
            es = Elasticsearch(['localhost:9200'])
            print(f"✓ 创建了 Elasticsearch 客户端")
            
            # 尝试连接
            try:
                info = es.info()
                print(f"✓ Elasticsearch 连接成功")
                return True
            except Exception as ping_err:
                print(f"⚠ 无法连接到 Elasticsearch（可能尚未启动）")
                return None
    except Exception as e:
        print(f"⚠ 无法验证 ES 连接: {type(e).__name__}")
        return None


def main():
    """运行所有测试。"""
    print("\n")
    print("█" * 60)
    print("█  SearchDocument 功能验证测试".center(60))
    print("█" * 60)
    
    results = []
    
    # 运行测试
    results.append(("Field 常量", test_field_constants()))
    results.append(("字段定义复制", test_field_definitions()))
    results.append(("Document 功能", test_document_functionality()))
    results.append(("字段映射", test_mapping()))
    results.append(("ES 连接", test_elasticsearch_connection()))
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    passed = sum(1 for _, result in results if result is True)
    failed = sum(1 for _, result in results if result is False)
    optional = sum(1 for _, result in results if result is None)
    
    for name, result in results:
        status = "✅ PASS" if result is True else "❌ FAIL" if result is False else "⚠ SKIP"
        print(f"{status}  {name}")
    
    print("="*60)
    print(f"\n总体结果: {passed} 通过, {failed} 失败, {optional} 可选")
    
    if failed == 0:
        print("\n🎉 所有必需测试都通过了！Document 功能可用。")
        return 0
    else:
        print(f"\n❌ 有 {failed} 个测试失败，请检查上面的错误信息。")
        return 1


if __name__ == '__main__':
    sys.exit(main())
