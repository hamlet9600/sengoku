#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: deluser.cgi
#	Description:
#		登録データ削除のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#	2002/11/06		1.11.1000		登録データを削除するとログがすべて
#									削除されるバグを修正
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'cgi-lib.pl';
require 'setting.pl';
require 'filerw.pl';
require 'cookie.pl';
require 'message.pl';
require 'mente.pl';
require 'userreg.pl';
require 'logrw.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);
@targs = split("\0", $inpt{'targ'});

# 共通チェック
&CheckValid(1);

# ユーザ削除実行
foreach $targ (@targs){
	&DelUser($targ);
}
$cnt = $#targs + 1;

# メッセージ表示
&ShowMessage('登録データ削除完了', "<em>$cnt件<\/em>の登録データを削除しました。", 'index.cgi');

exit;
