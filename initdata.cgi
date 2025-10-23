#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: initdata.cgi
#	Description:
#		ゲームデータ初期化のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/06		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード

require 'cookie.pl';
require 'mente.pl';
require 'gameprg.pl';
require 'filerw.pl';
require 'setting.pl';
require 'datarw.pl';
require 'logrw.pl';
require 'message.pl';

# --- --- --- メインルーチン

# 共通チェック
&CheckValid(0);

# 初期化実行
&InitGameData;

# システムメッセージ出力
@msg = ('','0','1','',time(),'','','','',"<p>ゲームデータが<em>初期化<\/em>されました。<\/p>");
&WriteLog(\@msg);

# メッセージ出力
$mssg = "<p>ゲームデータを初期化しました。<\/p>";
&ShowMessage('初期化完了', $mssg, 'index.cgi');

exit;


