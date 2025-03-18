# -*- coding: utf-8 -*-
"""
    @project: ekb
    @Author：13560107927
    @file： team.py
    @date：2025/3/17 星期一 23:12 
    @desc:
"""
import uuid

from django.contrib.postgres.fields import ArrayField
from django.db import models

from core.auth.authentication_constants import Group, Operate
from core.web.mixins.model_mixin import ModelMixin
from users.models.user import User

class AuthTargetType(models.TextChoices):
    """授权目标"""
    DATASET = Group.DATASET.value, '数据集'
    APPLICATION = Group.APPLICATION.value, '应用'


class AuthOperate(models.TextChoices):
    """授权权限"""
    MANAGE = Operate.MANAGE.value, '管理'

    USE = Operate.USE.value, "使用"

class Team(ModelMixin):
    """
    团队表
    """
    user = models.OneToOneField(User, primary_key=True, on_delete=models.DO_NOTHING, verbose_name="团队所有者")

    name = models.CharField(max_length=128, verbose_name="团队名称")

    class Meta:
        db_table = "team"

class TeamMember(ModelMixin):
    """
    团队成员
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    team = models.ForeignKey(Team, on_delete=models.DO_NOTHING, verbose_name="团队id")
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="成员用户id")

    class Meta:
        db_table = "team_member"

class TeamMemberPermission(ModelMixin):
    """
    团队成员权限
    """
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid1, editable=False, verbose_name="主键id")
    member = models.ForeignKey(TeamMember, on_delete=models.DO_NOTHING, verbose_name="团队成员")

    auth_target_type = models.CharField(verbose_name='授权目标', max_length=128, choices=AuthTargetType.choices,
                                        default=AuthTargetType.DATASET)

    target = models.UUIDField(max_length=128, verbose_name="数据集/应用id")

    operate = ArrayField(
        verbose_name="权限操作列表",
        base_field=models.CharField(
            max_length=256,
            blank=True,
            choices=AuthOperate.choices,
            default=AuthOperate.USE
        ),
    )

    class Meta:
        db_table = "team_member_permission"

