/********************************************************************************
** Form generated from reading UI file 'mainwindow.ui'
**
** Created by: Qt User Interface Compiler version 5.15.2
**
** WARNING! All changes made in this file will be lost when recompiling UI file!
********************************************************************************/

#ifndef UI_MAINWINDOW_H
#define UI_MAINWINDOW_H

#include <QtCore/QVariant>
#include <QtWidgets/QAction>
#include <QtWidgets/QApplication>
#include <QtWidgets/QMainWindow>
#include <QtWidgets/QMenu>
#include <QtWidgets/QMenuBar>
#include <QtWidgets/QStatusBar>
#include <QtWidgets/QToolBar>
#include <QtWidgets/QWidget>

QT_BEGIN_NAMESPACE

class Ui_MainWindow
{
public:
    QAction *action_pen;
    QAction *action_eraser;
    QAction *action_broken;
    QAction *action_short;
    QAction *action_gap;
    QAction *action_burr;
    QAction *action_cropper;
    QAction *action_hole;
    QAction *action_delete;
    QAction *action_zoomin;
    QAction *action_zoomout;
    QWidget *centralWidget;
    QMenuBar *menuBar;
    QMenu *menu;
    QMenu *menu_3;
    QMenu *menu_2;
    QMenu *menu_4;
    QMenu *menu_5;
    QToolBar *mainToolBar;
    QStatusBar *statusBar;

    void setupUi(QMainWindow *MainWindow)
    {
        if (MainWindow->objectName().isEmpty())
            MainWindow->setObjectName(QString::fromUtf8("MainWindow"));
        MainWindow->resize(1640, 777);
        MainWindow->setMinimumSize(QSize(1640, 0));
        MainWindow->setMaximumSize(QSize(1640, 16777215));
        action_pen = new QAction(MainWindow);
        action_pen->setObjectName(QString::fromUtf8("action_pen"));
        action_eraser = new QAction(MainWindow);
        action_eraser->setObjectName(QString::fromUtf8("action_eraser"));
        action_broken = new QAction(MainWindow);
        action_broken->setObjectName(QString::fromUtf8("action_broken"));
        action_short = new QAction(MainWindow);
        action_short->setObjectName(QString::fromUtf8("action_short"));
        action_gap = new QAction(MainWindow);
        action_gap->setObjectName(QString::fromUtf8("action_gap"));
        action_burr = new QAction(MainWindow);
        action_burr->setObjectName(QString::fromUtf8("action_burr"));
        action_cropper = new QAction(MainWindow);
        action_cropper->setObjectName(QString::fromUtf8("action_cropper"));
        action_hole = new QAction(MainWindow);
        action_hole->setObjectName(QString::fromUtf8("action_hole"));
        action_delete = new QAction(MainWindow);
        action_delete->setObjectName(QString::fromUtf8("action_delete"));
        action_zoomin = new QAction(MainWindow);
        action_zoomin->setObjectName(QString::fromUtf8("action_zoomin"));
        action_zoomout = new QAction(MainWindow);
        action_zoomout->setObjectName(QString::fromUtf8("action_zoomout"));
        centralWidget = new QWidget(MainWindow);
        centralWidget->setObjectName(QString::fromUtf8("centralWidget"));
        MainWindow->setCentralWidget(centralWidget);
        menuBar = new QMenuBar(MainWindow);
        menuBar->setObjectName(QString::fromUtf8("menuBar"));
        menuBar->setGeometry(QRect(0, 0, 1640, 23));
        menu = new QMenu(menuBar);
        menu->setObjectName(QString::fromUtf8("menu"));
        menu_3 = new QMenu(menu);
        menu_3->setObjectName(QString::fromUtf8("menu_3"));
        menu_2 = new QMenu(menuBar);
        menu_2->setObjectName(QString::fromUtf8("menu_2"));
        menu_4 = new QMenu(menuBar);
        menu_4->setObjectName(QString::fromUtf8("menu_4"));
        menu_5 = new QMenu(menuBar);
        menu_5->setObjectName(QString::fromUtf8("menu_5"));
        MainWindow->setMenuBar(menuBar);
        mainToolBar = new QToolBar(MainWindow);
        mainToolBar->setObjectName(QString::fromUtf8("mainToolBar"));
        MainWindow->addToolBar(Qt::TopToolBarArea, mainToolBar);
        statusBar = new QStatusBar(MainWindow);
        statusBar->setObjectName(QString::fromUtf8("statusBar"));
        MainWindow->setStatusBar(statusBar);

        menuBar->addAction(menu->menuAction());
        menuBar->addAction(menu_2->menuAction());
        menuBar->addAction(menu_4->menuAction());
        menuBar->addAction(menu_5->menuAction());
        menu->addAction(menu_3->menuAction());
        menu->addAction(action_delete);
        menu_3->addAction(action_broken);
        menu_3->addAction(action_short);
        menu_3->addAction(action_gap);
        menu_3->addAction(action_burr);
        menu_3->addAction(action_cropper);
        menu_3->addAction(action_hole);
        menu_2->addAction(action_pen);
        menu_2->addAction(action_eraser);
        menu_2->addAction(action_zoomin);
        menu_2->addAction(action_zoomout);

        retranslateUi(MainWindow);

        QMetaObject::connectSlotsByName(MainWindow);
    } // setupUi

    void retranslateUi(QMainWindow *MainWindow)
    {
        MainWindow->setWindowTitle(QCoreApplication::translate("MainWindow", "PCBAnnotationTool", nullptr));
        action_pen->setText(QCoreApplication::translate("MainWindow", "pen", nullptr));
#if QT_CONFIG(shortcut)
        action_pen->setShortcut(QCoreApplication::translate("MainWindow", "Q", nullptr));
#endif // QT_CONFIG(shortcut)
        action_eraser->setText(QCoreApplication::translate("MainWindow", "eraser", nullptr));
#if QT_CONFIG(shortcut)
        action_eraser->setShortcut(QCoreApplication::translate("MainWindow", "W", nullptr));
#endif // QT_CONFIG(shortcut)
        action_broken->setText(QCoreApplication::translate("MainWindow", "open", nullptr));
        action_short->setText(QCoreApplication::translate("MainWindow", "short", nullptr));
        action_gap->setText(QCoreApplication::translate("MainWindow", "mousebite", nullptr));
        action_burr->setText(QCoreApplication::translate("MainWindow", "spur", nullptr));
        action_cropper->setText(QCoreApplication::translate("MainWindow", "copper", nullptr));
        action_hole->setText(QCoreApplication::translate("MainWindow", "pinhole", nullptr));
        action_delete->setText(QCoreApplication::translate("MainWindow", "delete", nullptr));
        action_zoomin->setText(QCoreApplication::translate("MainWindow", "zoom-in(+)", nullptr));
#if QT_CONFIG(shortcut)
        action_zoomin->setShortcut(QCoreApplication::translate("MainWindow", "A", nullptr));
#endif // QT_CONFIG(shortcut)
        action_zoomout->setText(QCoreApplication::translate("MainWindow", "zoom-out(-)", nullptr));
#if QT_CONFIG(shortcut)
        action_zoomout->setShortcut(QCoreApplication::translate("MainWindow", "S", nullptr));
#endif // QT_CONFIG(shortcut)
        menu->setTitle(QCoreApplication::translate("MainWindow", "tools", nullptr));
        menu_3->setTitle(QCoreApplication::translate("MainWindow", "new", nullptr));
        menu_2->setTitle(QCoreApplication::translate("MainWindow", "draw", nullptr));
        menu_4->setTitle(QCoreApplication::translate("MainWindow", "shape", nullptr));
        menu_5->setTitle(QCoreApplication::translate("MainWindow", "help", nullptr));
    } // retranslateUi

};

namespace Ui {
    class MainWindow: public Ui_MainWindow {};
} // namespace Ui

QT_END_NAMESPACE

#endif // UI_MAINWINDOW_H
